# claude-design-skills-kr

[Claude Code](https://claude.com/claude-code) 에서 한국어로 쓰는 디자인/UI 에이전트 스킬 브라우저.
`/디자인` 슬래시 명령 하나로 124개 디자인 스킬을 한국어 검색·연상 매칭·미리보기 갤러리로 찾고,
마음에 드는 걸 골라 바로 구현시킬 수 있습니다.

```
/디자인            전체 목록
/디자인 다크모드    한국어 개념어 검색 (webgl·gsap 같은 전문용어 몰라도 됨)
/디자인 아이폰      연상 검색 — 브랜드명 → 연상되는 디자인 언어로 매칭
/디자인 전체보기    설치된 모든 스킬의 미리보기를 카테고리별 갤러리 이미지로
```

## 출처 (Source & Attribution)

이 저장소가 다루는 **디자인 스킬 콘텐츠 전체(123개 SKILL.md + 데모 이미지)는
[MengTo/Skills](https://github.com/MengTo/Skills) 원본 그대로**이며, 이 저장소는
그 콘텐츠를 복사해 담아두지 않습니다. `install.sh` 가 설치 시점에 항상 원본을
새로 클론해 옵니다. 원본 저장소는 MIT 라이선스이고, 저작자는 [Meng To](https://github.com/MengTo) 입니다.

이 저장소가 새로 더하는 것은:

- **한국어 검색어 확장** (`scripts/mengto-skills-list.py`) — "다크모드", "3d", "커서" 같은
  한국어 개념어를 실제 스킬 문서의 영어 키워드로 확장해 매칭합니다. `webgl`·`gsap` 같은
  영어 전문용어를 몰라도 찾을 수 있게 하는 게 목적입니다.
- **연상(연관) 검색** — "아이폰", "넷플릭스", "안드로이드" 같은 브랜드/제품명은 그 콘텐츠를
  직접 다루는 스킬이 없어도, 그 브랜드가 연상시키는 실제 디자인 언어(예: 아이폰 → 유리질감·
  미니멀·프리미엄 톤)로 대신 찾습니다. 모든 연상 키워드는 실제 스킬 문서에서 사용 빈도를
  확인한 뒤에만 사전에 넣었습니다(근거 없이 붙이지 않음). 결과에는 항상
  `연상 검색: "X" 를 직접 다루는 스킬은 없어서 → …` 로 그 사실을 밝힙니다.
- **미리보기 갤러리** (Pillow 기반) — 검색 결과 상위 스킬들의 데모 스크린샷을 한 장의
  격자 이미지로 합쳐서, 여러 번 열어보지 않고 한 번에 훑어볼 수 있게 합니다.
  `/디자인 전체보기` 는 설치된 모든 스킬을 카테고리별 갤러리 페이지로 만듭니다.
- **Claude Code 슬래시 명령** (`commands/디자인.md`) — 위 기능을 `/디자인` 한 줄로 쓸 수
  있게 묶은 것. 한국어 사용자가 Claude Code 안에서 원활히 쓸 수 있도록 만들었습니다.

즉 이 저장소는 MengTo/Skills 의 **한국어 사용성 레이어**입니다. 원본 콘텐츠의 저작권은
원저작자에게 있고, 이 저장소는 그 위에 얹는 검색·설치 도구만 제공합니다.

## 설치

```bash
git clone https://github.com/dawith-ai/claude-design-skills-kr.git
cd claude-design-skills-kr
./install.sh
```

`install.sh` 가 하는 일:

1. `MengTo/Skills` 를 새로 클론
2. 123개 스킬 폴더를 `~/.claude/skills/` 에 설치 (이미 같은 이름의 다른 스킬이 있으면 건드리지 않음)
3. 한국어 검색 스크립트를 `~/.claude/scripts/mengto-skills-list.py` 에 설치
4. `/디자인` 슬래시 명령을 `~/.claude/commands/디자인.md` 에 설치

## 나중에 스킬이 추가되면?

`MengTo/Skills` 에 새 스킬이 올라오면, 아래를 다시 실행하면 됩니다 — 새로 추가된
것만 신규 설치되고, 이미 있는 것도 최신 내용으로 갱신됩니다.

```bash
cd claude-design-skills-kr
git pull            # 이 저장소 자체(검색 스크립트·명령)도 최신화
./update.sh         # MengTo/Skills 를 다시 받아 동기화 + 사라진 스킬 정리
```

`update.sh` 는 `install.sh --prune` 과 같습니다. `--prune` 은 예전에 이 도구가
설치했지만 지금은 업스트림에서 사라진 스킬을 정리합니다 — **이 도구가 관리하는
`.mengto-manifest.json` 에 있던 것만** 지우고, 사용자가 따로 넣은 다른 스킬은
절대 건드리지 않습니다(직접 테스트로 확인).

### 자동 실행 (매주 한 번, macOS · Windows)

수동으로 매번 실행하기 귀찮다면, 아래로 매주 월요일 오전 10시에 자동으로
`update.sh` 가 돌게 등록할 수 있습니다.

```bash
./setup-auto-update.sh     # 등록
./remove-auto-update.sh    # 해제
```

OS 를 자동 감지해서 등록 방식이 다릅니다.

- **macOS** — `launchd` (LaunchAgent). `~/Library/LaunchAgents/` 에 plist 를 만들고 등록합니다.
- **Windows** — 작업 스케줄러(`schtasks.exe`). **Git Bash 에서 실행해야 합니다**
  (git 을 이미 설치했다면 [Git for Windows](https://git-scm.com/downloads/win) 에 포함되어 있습니다).
  `python3` 도 따로 설치되어 있어야 합니다(Git for Windows 에는 안 들어 있음).
- 그 외 OS(Linux 등) — 자동 등록 대신 `cron` 에 등록하는 명령을 안내합니다.

로그는 `~/.claude-design-skills-kr-update.log` 에 쌓입니다. 기본값으로 자동
설치되지는 않습니다 — 로컬에 조용히 도는 백그라운드 작업이라, 켤지 여부는
사용자가 명시적으로 정하는 게 맞다고 판단했습니다.

> **검증 상태**: macOS 경로는 실제로 등록·실행까지 확인했습니다(`launchctl list` 로
> 등록 확인, 래퍼를 직접 실행해 로그까지 정상 생성됨). **Windows 경로는 Windows
> 환경에서 직접 테스트하지 못했습니다** — `schtasks.exe`/`cygpath` 문법은 맞게
> 작성했지만, 실제 Windows 머신에서 문제가 있으면 이슈로 알려주세요.

설치 후 Claude Code 를 새로 시작하면 `/디자인` 이 바로 뜹니다.

### 요구 사항

- `git`, `python3` (필수)
- [Pillow](https://pypi.org/project/Pillow/) — `pip3 install Pillow` (미리보기 갤러리 기능에만 필요.
  없어도 검색·연상 매칭은 정상 동작합니다)

## 어떻게 매칭하나

- **정밀도 우선**: 먼저 스킬의 한 줄 설명(핵심 주제)에서만 찾고, 거기 없을 때만 본문 전체로
  검색 범위를 넓힙니다. "다크모드"처럼 흔한 단어를 본문 전체에서 찾으면 우발적 언급까지
  걸려 노이즈가 되기 때문입니다.
- **단어 경계 매칭**: `app` 이 `approach` 안에서 우연히 걸리는 것 같은 오탐을 막습니다.
- **연상 검색은 실사용 빈도로 검증**: 브랜드명을 디자인 개념으로 연결할 때, 그 개념 키워드가
  실제 스킬 문서에서 몇 번 쓰이는지 먼저 확인하고 나서만 사전에 넣습니다.
- 정말 대응되는 게 없으면 억지로 채우지 않고 정직하게 "없습니다"라고 말합니다
  (예: 이 스킬 팩엔 iPhone 앱 UI 목업 전용 콘텐츠가 없어 그렇게 답합니다).

## 라이선스

- 이 저장소(`claude-design-skills-kr`)의 코드(`install.sh`, `scripts/`, `commands/`, 이 README)는 MIT.
- 설치되는 스킬 콘텐츠는 [MengTo/Skills](https://github.com/MengTo/Skills) 의 MIT 라이선스를 따릅니다.
  이 저장소는 그 라이선스 조건을 바꾸지 않습니다.

## 면책

Meng To 또는 MengTo/Skills 프로젝트와 공식적으로 제휴되어 있지 않은 개인 프로젝트입니다.
