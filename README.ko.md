<!-- language-check: allow — public Korean README -->
<div align="center">

<img src="https://raw.githubusercontent.com/elfenomenokim/tmux-llm-rescue/main/docs/logo.svg" width="96" height="96" alt="되돌리기 화살표 안에 터미널이 있는 아이콘">

# tmux-llm-rescue

**tmux가 죽었나요? 클로드 코드, 코덱스, 키미와 하던 대화를 찾아 이어 하세요.**

[English](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/README.md) · [처음 쓰기](#처음-쓰기) · [명령과 설정](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/docs/ko/commands.md) · [비슷한 도구](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/docs/ko/commands.md#비슷한-도구)

[![PyPI](https://img.shields.io/pypi/v/tmux-llm-rescue)](https://pypi.org/project/tmux-llm-rescue/) [![라이선스](https://img.shields.io/github/license/elfenomenokim/tmux-llm-rescue)](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/LICENSE)

</div>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/elfenomenokim/tmux-llm-rescue/main/docs/demo/rescue-dark.gif">
    <img src="https://raw.githubusercontent.com/elfenomenokim/tmux-llm-rescue/main/docs/demo/rescue.gif" width="880" alt="tmux-llm-rescue를 치면 대화 세 개와 이어 하는 명령이 나오고, 다시 열 창을 미리 보여 주는 화면">
  </picture>
</p>

tmux가 죽으면 창은 사라지지만 대화는 디스크에 남아 있습니다. 문제는 어느 게 어느 건지 모른다는 것입니다. 이 도구는 남은 대화를 폴더와 함께 보여 주고, 이어 하는 명령까지 적어 줍니다. 맥과 리눅스에서 씁니다.

- `tmux-llm-rescue`: 방금까지 뭐 하고 있었지?
- `tmux-llm-rescue restore --dry-run`: 원래 창으로 돌려놓을 수 있는 게 뭐지?
- `tmux-llm-rescue --lookback 72h`: 그저께 죽었는데 그때는 기록을 안 해 뒀어.

## 다른 점

- **죽은 다음에 깔아도 됩니다.** 목록은 클로드 코드, 코덱스, 키미가 원래 저장해 두는 파일에서 읽어 옵니다.
- **폴더마다 들어가 볼 필요가 없습니다.** 프로젝트가 달라도, CLI가 달라도 최근 대화가 한 목록에 나옵니다. 그 아래 줄을 붙여 넣으면 이어집니다.
- **따로 엮을 것이 없습니다.** 패키지 하나만 깔면 됩니다. tmux 플러그인 관리자도, 에이전트 훅도 필요 없습니다. 대화 파일은 읽기만 합니다.
- **원래 창 이름으로 다시 열 수 있습니다.** 미리 기록해 뒀다면 어느 창 대화인지 확실한 것만 원래 폴더에서 엽니다. 헷갈리는 것은 짐작하지 않습니다.

창 배치는 [tmux-resurrect](https://github.com/tmux-plugins/tmux-resurrect)가, 대화는 이 도구가 되살립니다. 같이 써도 됩니다.

## 설치

tmux, 파이썬 3.9 이상, 그리고 쓰던 에이전트 CLI가 필요합니다.

```sh
uv tool install tmux-llm-rescue
```

`pipx install tmux-llm-rescue`도 됩니다. `tmux-llm-rescue --version`에 버전 번호가 나오면 끝입니다. `uv`로 깔았는데 명령을 못 찾으면 `uv tool update-shell`을 실행하고 터미널을 새로 여세요.

## 처음 쓰기

**1. 이미 죽었다면 바로 실행하세요.**

```sh
tmux-llm-rescue
```

대화마다 아래에 그 폴더로 가서 이어 하는 줄이 있습니다. 원하는 줄을 복사해 붙여 넣으세요. 기본은 최근 12시간이고, 더 오래된 건 `--lookback 72h`로 찾습니다.

**2. 다음을 위해 기록을 걸어 두세요.** tmux에 접속해 있고 상태 표시줄이 켜져 있는 동안 기록합니다. `~/.tmux.conf`에 아래 줄을 넣습니다. 테마가 `status-right`를 바꾼다면 그 뒤에 넣어야 합니다.

```tmux
set -ag status-right '#(TMUX=#{q:socket_path},0,0 tmux-llm-rescue record >/dev/null)'
```

tmux 안에서 `tmux source-file ~/.tmux.conf`를 실행합니다. 30초쯤 뒤 `ls ~/.local/state/tmux-llm-rescue/`에 `.jsonl` 파일이 보이면 된 것입니다. 안 보이면 `command -v tmux-llm-rescue`가 알려 주는 전체 경로를 그 줄에 적으세요.

**3. 다음에 또 죽으면** 먼저 확인하고 다시 여세요. tmux를 먼저 새로 켜도 죽기 전 기록은 남아 있습니다.

```sh
tmux-llm-rescue
tmux-llm-rescue restore --dry-run
tmux-llm-rescue restore
```

그다음 `tmux attach`로 들어갑니다. 몇 개만 열려면 목록의 번호를 `--only 1,2`처럼 붙이세요. `tmux -L work`처럼 쓰는 분은 모든 명령에 `-L work`를 붙입니다.

## 알아 둘 것

- `restore`는 죽기 전에 남긴 기록이 있어야 합니다. 그리고 확실한 창만 엽니다. 실행 명령에 세션 ID가 있었거나, 그 폴더에서 직전 12시간 동안 그 CLI로 나눈 대화가 하나뿐인 경우입니다. 나머지는 목록에서 골라 주세요.
- 다른 tmux 서버나 일반 터미널에 아직 열려 있는 대화는 실행 중인 줄 모를 수 있고, `--dry-run`에도 안 나타납니다. 닫거나 `--only`에서 빼야 두 번 열리지 않습니다.
- 다시 열 때는 기본 재개 명령만 씁니다. `--model`이나 `--dangerously-skip-permissions` 같은 옵션은 따라오지 않습니다. CLI를 끝내면 그 창도 닫힙니다.
- 목록에는 내가 입력한 말이나 대화 제목이 한 줄 보입니다. 화면을 공유할 때 주의하세요. 도구는 아무것도 외부로 보내지 않습니다.
- 윈도우는 지원하지 않습니다. WSL은 확인하지 않았습니다.

[전체 명령과 설정, 한계](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/docs/ko/commands.md) · [바뀐 점](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/CHANGELOG.md) · [기여](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/CONTRIBUTING.md)

---

대화를 되찾는 데 도움이 됐다면 별 하나 눌러 주세요. 다음에 tmux를 날린 사람이 찾기 쉬워집니다. 안 되는 게 있으면 [이슈](https://github.com/elfenomenokim/tmux-llm-rescue/issues)로 알려 주세요.

[MIT](https://github.com/elfenomenokim/tmux-llm-rescue/blob/main/LICENSE) · Anthropic, OpenAI, Moonshot AI와 관계없는 개인 프로젝트입니다.
