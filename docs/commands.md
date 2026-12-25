# Commands, settings and limits

[README](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/README.md) · [한국어](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/docs/ko/commands.md)

## Commands

| Command | What it does |
| --- | --- |
| `tmux-llm-rescue` | Lists local sessions with row numbers, resume commands and the recorded window. |
| `tmux-llm-rescue --json` | The same list for scripts, with the matched pane for each session. |
| `tmux-llm-rescue record` | Saves the server's sessions, windows, panes, working directories, command lines and the time. |
| `tmux-llm-rescue restore --dry-run` | Shows the windows and commands `restore` would create. Changes nothing. |
| `tmux-llm-rescue restore` | Creates new windows or sessions for the matched conversations. |
| `tmux-llm-rescue restore --only 1,2` | Restores those rows of the list and says why if one cannot be restored. |

| Option | Meaning |
| --- | --- |
| `-L NAME` | Use a named tmux socket. Inside tmux the current socket is the default; outside, the default socket. |
| `--lookback 72h` | How far back to look for activity. Default `12h`; units `s`, `m`, `h`, `d`. |
| `--since TIME` | Treat this as the crash time: an ISO time, or an offset such as `30m`. |

## Recording

The `status-right` line in the README records on each status line refresh, and only while a client is attached. For a detached server, run `tmux-llm-rescue record -L NAME` from cron or another scheduler. Recording needs the server to be alive. The command line in `~/.tmux.conf` must be able to find the tool: the tmux server's PATH can differ from your shell's.

Records are kept per socket under `~/.local/state/tmux-llm-rescue/`, or `$XDG_STATE_HOME/tmux-llm-rescue/`. The last 256 are kept, plus the latest one from a previous server. After a restart, recovery uses the last record made before the new server started. If the server restarts twice before you restore, only the more recent previous run is used.

A record holds working directories, window names and the command lines of pane processes. A secret typed as a command-line argument would be in it.

## How a pane is matched

1. A pane whose process command line carried a session ID (`claude --resume ID`, `codex resume ID`, `kimi --resume ID`, `kimi-code --session ID`) is matched by that ID.
2. Otherwise the CLI and the working directory must point to exactly one pane and exactly one session in the lookback window.

A session with that ID in a live process is marked `[running]` and is not restored. On the server you restore into, a live agent pane with no visible ID blocks restoring the same CLI in the same directory. A new CLI on another server, or in a plain terminal, may show no ID to this tool.

## Where sessions are read from

| CLI | Session root | Resume command |
| --- | --- | --- |
| Claude Code | `~/.claude` (`CLAUDE_CONFIG_DIR`) | `claude --resume {sid}` |
| Codex | `~/.codex` (`CODEX_HOME`) | `codex resume {sid}` |
| Kimi CLI | `~/.kimi` (`KIMI_SHARE_DIR`) | `kimi --resume {sid}` |
| Kimi Code CLI | `~/.kimi-code` (`KIMI_CODE_HOME`) | `kimi-code --session {sid}` |

To replace these defaults, create `~/.config/tmux-llm-rescue/config.toml` (or under `$XDG_CONFIG_HOME`) and list every home to scan, one `[[homes]]` block each, with every value quoted. Put `{sid}` where the CLI expects the ID. The command is run as arguments, so it can be an executable or an `env` prefix.

```toml
[[homes]]
family = "codex"
root = "~/.codex-work"
resume_command = 'env CODEX_HOME=/path/to/.codex-work codex resume {sid}'
```

## Limits

- A session with no activity in the lookback window is not listed. Widen it with `--lookback`.
- Older, missing or ambiguous session data can leave a pane unmatched.
- Codex subagent threads are not listed; resume their parent session.
- The Kimi CLI's hashed layout needs a working directory entry in `kimi.json` or a matching recorded pane.
- Only local session files are read. Antigravity and remote conversation stores are not covered.
- `restore` creates new windows. Several recovered panes of one window share a new tiled window; shell panes and other programs are not brought back.
- The restored window runs the CLI directly with the resume command. Your earlier flags are not carried over, and the window closes when the CLI exits.
- The status line job runs only while a client displays the status line.
- macOS and Linux. Windows is not supported; WSL is untested.

## Similar tools

Checked on 2026-12-26 from each project's README.

| Tool | Choose it when |
| --- | --- |
| [tmux-resurrect](https://github.com/tmux-plugins/tmux-resurrect), with [tmux-continuum](https://github.com/tmux-plugins/tmux-continuum) | You want the exact pane layout and ordinary programs back. |
| [tmux-assistant-resurrect](https://github.com/timvw/tmux-assistant-resurrect) | You use tmux-resurrect and want agents resumed automatically in their original panes with their flags. It covers more CLIs and installs hooks or plugins for some. |
| [tmux-claude-resurrect](https://github.com/yehudat/tmux-claude-resurrect) | You only use Claude Code and want it resumed automatically through a tmux plugin and a Claude Code plugin. |
| tmux-llm-rescue | You want a list after the fact without having set anything up, or you want to choose what reopens and change no tmux or agent settings beyond one status line entry. |

## Development

```sh
python -m unittest discover -s tests -v
```

The demo is recorded with [VHS](https://github.com/charmbracelet/vhs) from made-up sessions: `vhs docs/demo/rescue.tape`.
