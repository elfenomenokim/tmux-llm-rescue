"""Build made-up sessions and a recording, then print the shell settings the demo uses.

The tape runs `eval "$(python3 docs/demo/replay.py)"` off screen, so the commands
on screen are the real ones. Everything lives under /tmp/tlr-demo and a private
TMUX_TMPDIR, so no real session or tmux server is read.
"""

import hashlib
import json
import os
import shlex
import shutil
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
ROOT = Path("/tmp/tlr-demo")
ANCHOR = datetime.fromisoformat("2026-02-02T10:02:00+00:00").timestamp()
CLAUDE = "d5c23ff8-8e76-4ffe-9732-648f5669d3f3"
CODEX = "7442a0d9-33e7-4722-8f9e-bb2f6c1d30f5"
KIMI = "session_0b8e1c52-4f0a-4d8e-9a31-6c2f9d7e5a10"


def stamp(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).isoformat()


def write(path, *rows, mtime=ANCHOR):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
    os.utime(path, (mtime, mtime))


shutil.rmtree(ROOT, ignore_errors=True)
home = ROOT / "home"
work = {name: ROOT / name for name in ("shop", "api", "blog")}
for directory in (*work.values(), home, ROOT / "bin", ROOT / "tmux"):
    directory.mkdir(parents=True)

write(home / ".claude" / "projects" / "-tmp-shop" / f"{CLAUDE}.jsonl",
      {"type": "user", "cwd": str(work["shop"]), "timestamp": stamp(ANCHOR - 120),
       "message": {"content": "Fix the failing checkout test"}})

rollout = home / ".codex" / "sessions" / "2026" / "02" / "02" / f"rollout-2026-02-02T09-20-00-{CODEX}.jsonl"
write(rollout, {"type": "session_meta", "timestamp": stamp(ANCHOR - 2400),
                "payload": {"id": CODEX, "cwd": str(work["api"])}},
      {"timestamp": stamp(ANCHOR - 480)})
database = sqlite3.connect(home / ".codex" / "state_5.sqlite")
database.execute("CREATE TABLE threads (id TEXT, cwd TEXT, updated_at REAL, title TEXT, "
                 "source TEXT, rollout_path TEXT, created_at REAL)")
database.execute("INSERT INTO threads VALUES (?, ?, ?, ?, 'cli', ?, ?)",
                 (CODEX, str(work["api"]), ANCHOR - 480, "Add rate limiting to the login API",
                  str(rollout), ANCHOR - 2400))
database.commit()
database.close()

kimi = home / ".kimi-code"
kimi_session = kimi / "sessions" / "blog" / KIMI
write(kimi / "session_index.jsonl",
      {"sessionId": KIMI, "sessionDir": str(kimi_session), "workDir": str(work["blog"])})
write(kimi_session / "state.json", {"custom_title": "Draft the release notes"})
write(kimi_session / "wire.jsonl", {"timestamp": ANCHOR - 900})

panes = [{"family": family, "sid": sid, "session": "work", "session_id": "$0", "window": name,
          "window_id": f"@{i}", "pane_id": f"%{i}", "cwd": str(work[name])}
         for i, (name, family, sid) in enumerate(
             (("shop", "claude", CLAUDE), ("api", "codex", CODEX), ("blog", "kimi", KIMI)), 1)]
key = hashlib.sha256(b"default").hexdigest()[:24]
write(ROOT / "state" / "tmux-llm-rescue" / f"{key}.jsonl",
      {"ts": ANCHOR, "server": {"start": ANCHOR - 3600, "pid": 1}, "panes": panes})

command = ROOT / "bin" / "tmux-llm-rescue"
command.write_text(f"#!/bin/sh\nPYTHONPATH={shlex.quote(str(BASE))} PYTHONDONTWRITEBYTECODE=1 "
                   f"exec {shlex.quote(sys.executable)} -m tmux_llm_rescue.cli \"$@\"\n", encoding="utf-8")
command.chmod(0o755)

print("unset TMUX CLAUDE_CONFIG_DIR CODEX_HOME KIMI_SHARE_DIR KIMI_CODE_HOME XDG_CONFIG_HOME")
for name, value in (("HOME", home), ("XDG_STATE_HOME", ROOT / "state"), ("TMUX_TMPDIR", ROOT / "tmux"),
                    ("TZ", "UTC"), ("PATH", f"{ROOT / 'bin'}:{os.environ['PATH']}")):
    print(f"export {name}={shlex.quote(str(value))}")
