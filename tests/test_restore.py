import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tmux_llm_rescue import cli, config, restore, topology


def pane(i, cwd, sid=None, window="@1"):
    return {"pane_id": f"%{i}", "window_id": window, "session": "work", "session_id": "$4",
            "window": "review | notes", "cwd": cwd, "family": "codex", "sid": sid}


def row(sid, cwd):
    return {"sid": sid, "cwd": cwd, "family": "codex", "argv": ("codex", "resume", sid)}


class RestoreTest(unittest.TestCase):
    def test_history_between_compactions_ignores_torn_append_and_keeps_previous_server(self):
        old = {"ts": 2, "server": {"pid": 1, "start": 1}, "panes": []}
        rows = [{"ts": ts, "server": {"pid": 2, "start": 3}, "panes": []}
                for ts in range(3, 303)]
        complete = b"".join(json.dumps(r).encode() + b"\n" for r in [old, *rows])
        next_row = dict(rows[-1], ts=303)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.jsonl"
            for tail in (b'{"ts":', b'{"name":"\xe2', json.dumps(next_row).encode()):
                path.write_bytes(complete + tail)
                history = topology.read_history(path)
                self.assertEqual(history, [old, *rows[-255:]])
                self.assertEqual(topology.select_snapshot(history, rows[-1]), old)
            topology.record(SimpleNamespace(history=path), capture_snapshot=lambda _: next_row)
            self.assertEqual(topology.read_history(path), [old, *rows[-254:], next_row])

    def test_record_writes_window_index_and_owner_argv_and_keeps_old_snapshot(self):
        sid = "7442a0d9-33e7-4722-8f9e-bb2f6c1d30f5"
        argv = f"codex resume {sid}"
        old = {"ts": 20, "server": {"start": 10, "pid": 100}, "panes": [pane(1, "/work")]}
        fields = ("200", "30", "work", "$1", "@8", "4", "review | notes",
                  "%9", "0", "123", "/work", "zsh", "0")
        tmux = SimpleNamespace(returncode=0, stdout=r"\037".join(fields), stderr="")
        ps = SimpleNamespace(stdout=f"123 1 -zsh\n124 123 {argv}\n")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.jsonl"
            path.write_text(json.dumps(old) + "\n")
            socket = SimpleNamespace(run=lambda *args: tmux, history=path)
            with patch.object(topology.subprocess, "run", return_value=ps):
                recorded = topology.record(socket)
            self.assertEqual(topology.read_history(path), [old, recorded])
        current, = recorded["panes"]
        self.assertEqual((current["win_index"], current["argv"], current["sid"]), ("4", argv, sid))

    def test_scan_and_restore_commands_run_with_live_sessions(self):
        sid = "7442a0d9-33e7-4722-8f9e-bb2f6c1d30f5"
        fields = ("200", "30", "work", "$1", "@8", "4", "review", "%9", "0", "123", "/work", "zsh", "0")
        tmux = SimpleNamespace(returncode=0, stdout=r"\037".join(fields), stderr="")
        ps = SimpleNamespace(stdout=f"123 1 -zsh\n124 123 codex resume {sid}\n")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.jsonl"
            old = {"ts": 20, "server": {"start": 10, "pid": 100}, "panes": [pane(1, "/work", sid)]}
            path.write_text(json.dumps(old) + "\n")
            socket = SimpleNamespace(run=lambda *args: tmux, history=path, name=None)
            for args in ([], ["--json"], ["restore", "--dry-run"]):
                with self.subTest(args=args), \
                        patch.object(topology, "socket_target", return_value=socket), \
                        patch.object(topology.subprocess, "run", return_value=ps), \
                        patch.object(cli, "load_homes", return_value=[]), \
                        patch.object(cli, "discover", return_value=[]), \
                        contextlib.redirect_stdout(io.StringIO()), \
                        contextlib.redirect_stderr(io.StringIO()) as errors:
                    self.assertEqual(cli.main(args), 0, errors.getvalue())

    def test_recorded_identity_precedes_cwd_matching_and_only_skips_running(self):
        with tempfile.TemporaryDirectory() as directory:
            candidates = [row("first", directory), row("second", directory)]
            snapshot = {"ts": 100, "panes": [pane(1, directory), pane(2, directory, "first")]}
            matches = topology.match_panes(snapshot, candidates)
            self.assertEqual(matches["%2"][0], candidates[0])
            self.assertEqual(matches["%1"][0], candidates[1])
            launches, notes = restore.plan(snapshot, candidates, matches, None,
                                           {("codex", "first")}, restore.numbers("1,2"))
            self.assertEqual([launch.number for launch in launches], [2])
            self.assertEqual(notes, ["1. Already running"])
            launches, _ = restore.plan(snapshot, candidates, matches, None, set(), restore.numbers("1"))
            self.assertEqual([launch.number for launch in launches], [1])

    def test_ambiguous_and_unidentified_live_sessions_do_not_launch(self):
        with tempfile.TemporaryDirectory() as directory:
            a, b = row("a", directory), row("b", directory)
            snapshot = {"ts": 100, "panes": [pane(1, directory)]}
            self.assertEqual(topology.match_panes(snapshot, [a, b]), {})
            matches = topology.match_panes(snapshot, [a])
            launches, notes = restore.plan(snapshot, [a], matches, {"panes": [pane(2, directory)]}, set())
            self.assertFalse(launches)
            self.assertIn("live codex pane", notes[0])

    def test_unmatched_rows_are_counted_once_unless_named_by_only(self):
        with tempfile.TemporaryDirectory() as directory:
            candidates = [row("kept", directory), row("old", "/elsewhere"), row("older", "/elsewhere")]
            snapshot = {"ts": 100, "panes": [pane(1, directory, "kept")]}
            matches = topology.match_panes(snapshot, candidates)
            launches, notes = restore.plan(snapshot, candidates, matches, None, set())
            self.assertEqual([launch.number for launch in launches], [1])
            self.assertEqual(len(notes), 1)
            self.assertIn("Left out 2 listed session(s)", notes[0])
            _, notes = restore.plan(snapshot, candidates, matches, None, set(), restore.numbers("2"))
            self.assertEqual(notes, ["2. No unambiguous recorded pane"])

    def test_exec_creates_a_new_window_in_existing_session_and_splits_only_its_id(self):
        cwd = "/example/#{pane_id}"
        launches = [restore.Launch(i, "work", "@1", "same #{name};", cwd, ("codex", "resume", sid))
                    for i, sid in ((1, "a"), (2, "b"))]
        calls = []

        def command(*args):
            calls.append(args)
            return SimpleNamespace(returncode=0, stdout="$4 @9\n", stderr="")

        socket = SimpleNamespace(run=command, address="example", option="-L")
        current = {"panes": [pane(9, cwd, "other", "@5")]}
        with contextlib.redirect_stdout(io.StringIO()) as preview:
            restore.describe(launches, current, socket)
        self.assertIn("Create window 'work' / 'same #{name};'", preview.getvalue())
        self.assertIn("Split new window", preview.getvalue())
        self.assertEqual(calls, [])
        with patch.object(restore.shutil, "which", return_value="/bin/codex"):
            restore.execute(launches, current, socket)
        self.assertEqual(calls[0][:6], ("new-window", "-d", "-t", "$4:", "-n", r"same ##{name}\;"))
        self.assertEqual(calls[0][-5:], ("/example/##{pane_id}", "/usr/bin/env", "codex", "resume", "a"))
        self.assertEqual(calls[1][:4], ("split-window", "-d", "-t", "@9"))
        self.assertEqual(calls[2], ("select-layout", "-t", "@9", "tiled"))

    def test_snapshot_before_restart_is_selected_even_with_newer_record(self):
        old = {"ts": 20.8, "server": {"start": 10, "pid": 100}}
        new = {"ts": 21.4, "server": {"start": 20, "pid": 101}}
        self.assertIs(topology.select_snapshot([old, new], new), old)
        self.assertIs(topology.select_snapshot([old, new], new, as_of=22), new)

    def test_config_on_python_without_tomllib(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.toml"
            path.write_text('[[homes]] # selected profile\nfamily = "codex"\nroot = "~/.other"\n'
                            """resume_command = 'env "CODEX_HOME=/two words" codex resume {sid}'\n""")
            with patch.object(config, "tomllib", None):
                home, = config.load_homes(path)
            self.assertEqual(home.argv("abc"), ("env", "CODEX_HOME=/two words", "codex", "resume", "abc"))
