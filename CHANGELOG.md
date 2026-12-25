# Changelog

## 0.1.4 — 2026-12-26

- `restore` without `--only` now counts the sessions it leaves out in one line. It used
  to print one "No unambiguous recorded pane" line per listed session, which buried the plan.
- A half-written last line in the history file is ignored, so an interrupted write is
  never read as a snapshot.
- New README in English and Korean; commands, settings and limits moved to `docs/`.

## 0.1.3 — 2026-12-17

- Fix the scan and `restore`, which stopped with `too many values to unpack` in 0.1.2.

## 0.1.2 — 2026-11-22

- Record tmux window indexes and the owning process command line in new snapshots.
  Previously recorded snapshots remain readable.

## 0.1.1 — 2026-11-22

- Install from PyPI: `pipx install tmux-llm-rescue`.

## 0.1.0 — 2026-11-22

- Scan local Claude Code, Codex and Kimi sessions and show numbered resume commands.
- Record separate tmux layout histories for each named socket.
- Preview or explicitly restore selected sessions to newly created windows.
