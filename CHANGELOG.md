# Changelog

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
