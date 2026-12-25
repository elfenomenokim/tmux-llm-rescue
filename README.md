<div align="center">

<img src="https://raw.githubusercontent.com/elfenomenokim/tmux-llm-rescue/main/docs/logo.svg" width="96" height="96" alt="A terminal pane inside a restore arrow">

# tmux-llm-rescue

**tmux died? Find your Claude Code, Codex and Kimi conversations and pick them up again.**

[한국어](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/README.ko.md) · [Quick start](#quick-start) · [Commands](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/docs/commands.md) · [Similar tools](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/docs/commands.md#similar-tools)

[![PyPI](https://img.shields.io/pypi/v/tmux-llm-rescue)](https://pypi.org/project/tmux-llm-rescue/) [![license](https://img.shields.io/github/license/elfenomenokim/tmux-llm-rescue)](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/LICENSE)

</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/tmux-llm-rescue/main/docs/demo/rescue-dark.gif">
    <img src="https://raw.githubusercontent.com/elfenomenokim/tmux-llm-rescue/main/docs/demo/rescue.gif" width="880" alt="tmux-llm-rescue lists three conversations with their resume commands, then shows the windows restore would reopen">
  </picture>
</p>

When a tmux server goes away, so does every pane that had an agent in it. The conversations are still on your disk, filed under IDs you never wrote down. This lists them with their folder and the command that resumes each one. It runs on macOS and Linux.

- `tmux-llm-rescue`: what was I just working on?
- `tmux-llm-rescue restore --dry-run`: which of those can go back into their windows?
- `tmux-llm-rescue --lookback 72h`: it died two days ago and nothing was recording.

## Why

- **It helps even if you install it after the crash.** The list comes from the session files the three CLIs already write.
- **You stop hunting folder by folder.** Recent conversations from every project and all three CLIs land in one list, each with a `cd … && claude --resume …` style line to paste.
- **There is nothing to wire in.** One Python package with no dependencies: no tmux plugin manager, no agent hooks. It reads session files and does not write to them.
- **Windows can come back under their old names.** With a recording, `restore` reopens the conversations it can place, in the same folder. It does not guess between two.

[tmux-resurrect](https://github.com/tmux-plugins/tmux-resurrect) brings back your layout; this brings back the conversations. They work side by side.

## Install

You need tmux, Python 3.9 or newer and the agent CLI you were using.

```sh
uv tool install tmux-llm-rescue
```

Or `pipx install tmux-llm-rescue`. `tmux-llm-rescue --version` prints a version number when it is ready. If the shell cannot find it after `uv`, run `uv tool update-shell` and open a new terminal.

## Quick start

**1. Already crashed? Run it now.**

```sh
tmux-llm-rescue
```

Under each conversation is a line that changes to its folder and resumes it. Paste the one you want. It looks back 12 hours; `--lookback 72h` looks further.

**2. Record your panes, so next time the windows can be rebuilt.** This records while you are attached and the status line is on. Add this to `~/.tmux.conf`, after any theme that sets `status-right`:

```tmux
set -ag status-right '#(TMUX=#{q:socket_path},0,0 tmux-llm-rescue record >/dev/null)'
```

Inside tmux, load it with `tmux source-file ~/.tmux.conf`. Half a minute later, `ls ~/.local/state/tmux-llm-rescue/` should show a `.jsonl` file. If it does not, put the full path from `command -v tmux-llm-rescue` in the line.

**3. After the next crash,** look first, then reopen. Starting tmux again first is fine; the record from before the crash is kept.

```sh
tmux-llm-rescue
tmux-llm-rescue restore --dry-run
tmux-llm-rescue restore
```

Then `tmux attach`. Add `--only 1,2` to reopen just those row numbers from the list, and `-L work` to every command if you use `tmux -L work`.

## Before you use it

- `restore` needs a recording from before the crash. It reopens a pane it can identify: its command line had the session ID, or it was the only conversation of that CLI in that folder in the previous 12 hours. Pick the rest from the list.
- A conversation still open on another tmux server or a plain terminal may not be recognised as running, in the dry run either. Close it or leave it out with `--only`, so it does not run twice.
- Reopened sessions use the plain resume command. Flags such as `--model` or `--dangerously-skip-permissions` are not carried over, and quitting the CLI closes that window.
- The list shows a line of your own prompts or session titles. Mind that when you share your screen. The tool itself sends nothing over the network.
- No Windows support. WSL is untested.

[Commands, settings and all limits](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/docs/commands.md) · [Changes](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/CHANGELOG.md) · [Contributing](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/CONTRIBUTING.md)

---

If it got a conversation back for you, a star helps the next person who loses a tmux server find it. Something missing? [Open an issue](https://github.com/elfenomenokim/tmux-llm-rescue/issues).

[MIT](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/LICENSE) · Not affiliated with Anthropic, OpenAI or Moonshot AI.
