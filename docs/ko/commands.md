<!-- language-check: allow — public Korean documentation -->
# 명령, 설정, 한계

[README](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/README.ko.md) · [English](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/docs/commands.md)

## 명령

| 명령 | 하는 일 |
| --- | --- |
| `tmux-llm-rescue` | 이 컴퓨터의 대화를 번호, 재개 명령, 기록된 창과 함께 보여 줍니다. |
| `tmux-llm-rescue --json` | 같은 목록을 스크립트용으로 냅니다. 맞춰진 pane도 들어 있습니다. |
| `tmux-llm-rescue record` | 서버의 세션, 창, pane, 작업 폴더, 실행 명령, 시각을 저장합니다. |
| `tmux-llm-rescue restore --dry-run` | 어떤 창을 어떤 명령으로 열지 보여 주기만 합니다. |
| `tmux-llm-rescue restore` | 맞춰진 대화를 새 창이나 새 세션으로 엽니다. |
| `tmux-llm-rescue restore --only 1,2` | 그 번호만 엽니다. 못 여는 번호는 이유를 알려 줍니다. |

| 옵션 | 뜻 |
| --- | --- |
| `-L 이름` | 이름 붙인 tmux 소켓을 씁니다. tmux 안에서는 지금 소켓, 밖에서는 기본 소켓입니다. |
| `--lookback 72h` | 활동을 얼마나 거슬러 찾을지 정합니다. 기본은 `12h`이고 `s`, `m`, `h`, `d`를 씁니다. |
| `--since 시각` | 죽은 시각을 지정합니다. ISO 시각이나 `30m` 같은 상대 시간을 씁니다. |

## 기록

README의 `status-right` 줄은 상태 표시줄이 갱신될 때마다 기록합니다. tmux에 접속해 있는 동안만 돕니다. 접속 없이 도는 서버는 cron 같은 스케줄러에서 `tmux-llm-rescue record -L 이름`을 실행하세요. 기록은 서버가 살아 있을 때만 됩니다. tmux 서버의 PATH는 셸과 다를 수 있으니 도구를 못 찾으면 전체 경로를 적으세요.

기록은 소켓별로 `~/.local/state/tmux-llm-rescue/`(또는 `$XDG_STATE_HOME/tmux-llm-rescue/`)에 저장됩니다. 최근 256개와 이전 서버의 마지막 기록을 남깁니다. tmux가 다시 켜진 뒤에는 새 서버가 뜨기 전의 마지막 기록을 씁니다. 복구하기 전에 두 번 다시 켜졌다면 바로 앞 실행의 기록만 씁니다.

기록에는 작업 폴더, 창 이름, pane에서 돌던 프로세스의 실행 명령이 들어갑니다. 비밀번호를 명령 인수로 넘겼다면 그것도 남습니다.

## 창과 대화를 맞추는 방법

1. 실행 명령에 세션 ID가 있던 pane(`claude --resume ID`, `codex resume ID`, `kimi --resume ID`, `kimi-code --session ID`)은 그 ID로 맞춥니다.
2. ID가 없으면, 같은 CLI와 같은 폴더의 pane이 하나이고 찾는 기간 안의 대화도 하나일 때만 맞춥니다.

그 ID를 가진 프로세스가 살아 있으면 `[running]`으로 표시하고 열지 않습니다. 복구해 넣을 서버에 ID를 알 수 없는 에이전트 pane이 살아 있으면, 같은 CLI와 같은 폴더의 대화는 열지 않습니다. 다른 서버나 일반 터미널에서 새로 시작한 CLI는 ID가 보이지 않을 수 있습니다.

## 대화를 읽는 위치

| CLI | 저장 위치 | 재개 명령 |
| --- | --- | --- |
| Claude Code | `~/.claude` (`CLAUDE_CONFIG_DIR`) | `claude --resume {sid}` |
| Codex | `~/.codex` (`CODEX_HOME`) | `codex resume {sid}` |
| Kimi CLI | `~/.kimi` (`KIMI_SHARE_DIR`) | `kimi --resume {sid}` |
| Kimi Code CLI | `~/.kimi-code` (`KIMI_CODE_HOME`) | `kimi-code --session {sid}` |

기본 위치를 바꾸려면 `~/.config/tmux-llm-rescue/config.toml`(또는 `$XDG_CONFIG_HOME` 아래)을 만들고 찾을 위치를 모두 적으세요. 위치마다 `[[homes]]` 블록을 하나씩 쓰고 값은 따옴표로 묶습니다. CLI가 ID를 받는 자리에 `{sid}`를 넣습니다. 명령은 인수로 그대로 실행되므로 실행 파일이나 `env`로 시작하는 형태를 쓸 수 있습니다.

```toml
[[homes]]
family = "codex"
root = "~/.codex-work"
resume_command = 'env CODEX_HOME=/path/to/.codex-work codex resume {sid}'
```

## 한계

- 찾는 기간 안에 활동이 없던 대화는 목록에 없습니다. `--lookback`을 늘리세요.
- 대화 파일이 오래됐거나 없거나 여러 개면 pane을 못 맞출 수 있습니다.
- 코덱스의 하위 에이전트 대화는 목록에 없습니다. 상위 대화를 재개하세요.
- 해시 경로를 쓰는 Kimi CLI는 `kimi.json`의 작업 폴더나 일치하는 pane 기록이 필요합니다.
- 이 컴퓨터의 파일만 읽습니다. Antigravity와 원격에 저장된 대화는 대상이 아닙니다.
- `restore`는 새 창을 만듭니다. 한 창에 있던 여러 pane은 새 창에 타일 형태로 배치합니다. 일반 셸과 다른 프로그램은 되살리지 않습니다.
- 다시 연 창은 재개 명령으로 CLI를 바로 실행합니다. 전에 붙였던 옵션은 따라오지 않고, CLI를 끝내면 창이 닫힙니다.
- 상태 표시줄 기록은 접속해 있는 화면이 있을 때만 돕니다.
- 맥과 리눅스에서 씁니다. 윈도우는 지원하지 않고 WSL은 확인하지 않았습니다.

## 비슷한 도구

2026-12-26에 각 프로젝트의 README를 보고 정리했습니다.

| 도구 | 이럴 때 고르세요 |
| --- | --- |
| [tmux-resurrect](https://github.com/tmux-plugins/tmux-resurrect) + [tmux-continuum](https://github.com/tmux-plugins/tmux-continuum) | pane 배치와 일반 프로그램을 그대로 되살리고 싶을 때 |
| [tmux-assistant-resurrect](https://github.com/timvw/tmux-assistant-resurrect) | tmux-resurrect를 쓰고 있고, 원래 pane에 옵션까지 붙여 자동으로 재개하고 싶을 때. 지원 CLI가 더 많고 일부는 훅이나 플러그인을 설치합니다. |
| [tmux-claude-resurrect](https://github.com/yehudat/tmux-claude-resurrect) | 클로드 코드만 쓰고, tmux 플러그인과 클로드 코드 플러그인으로 자동 재개하고 싶을 때 |
| tmux-llm-rescue | 아무 설정 없이 죽은 뒤에 목록을 보고 싶을 때, 또는 상태 표시줄 한 줄 말고는 설정을 바꾸지 않고 열 것을 직접 고르고 싶을 때 |

## 개발

```sh
python -m unittest discover -s tests -v
```

데모는 가짜 대화를 만들어 [VHS](https://github.com/charmbracelet/vhs)로 녹화합니다: `vhs docs/demo/rescue.tape`.
