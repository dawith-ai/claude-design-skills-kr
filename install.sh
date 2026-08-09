#!/usr/bin/env bash
# claude-design-skills-kr 설치 스크립트
#
# 이 저장소는 MengTo/Skills(https://github.com/MengTo/Skills, MIT)를 원본 그대로
# 새로 내려받아 ~/.claude/skills/ 에 설치하고, 한국어 검색·연상 매칭·미리보기
# 갤러리 레이어(scripts/mengto-skills-list.py, commands/디자인.md)를 얹는다.
# 스킬 콘텐츠 자체는 이 저장소에 복사해 두지 않는다 — 항상 원본을 그대로 받는다.
set -euo pipefail

SKILLS_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
COMMANDS_DIR="${CLAUDE_COMMANDS_DIR:-$HOME/.claude/commands}"
SCRIPTS_DIR="${CLAUDE_SCRIPTS_DIR:-$HOME/.claude/scripts}"
REPO_URL="https://github.com/MengTo/Skills.git"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "── 사전 확인 ──────────────────────────────"
command -v git >/dev/null || { echo "git 이 필요합니다."; exit 1; }
command -v python3 >/dev/null || { echo "python3 이 필요합니다."; exit 1; }
if python3 -c "import PIL" 2>/dev/null; then
  echo "✓ Pillow 있음 — 미리보기 갤러리 기능 사용 가능"
else
  echo "⚠ Pillow 없음 — 검색/연상 매칭은 되지만 모아보기·갤러리 이미지는 생성 안 됨"
  echo "  (선택) pip3 install Pillow"
fi

echo
echo "── MengTo/Skills 내려받기 ─────────────────"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
git clone --depth 1 "$REPO_URL" "$TMP/Skills" --quiet
echo "✓ 클론 완료: $REPO_URL"

echo
echo "── 스킬 설치 (~/.claude/skills/) ──────────"
mkdir -p "$SKILLS_DIR"
python3 - "$TMP/Skills/agent-skills" "$SKILLS_DIR" <<'PY'
import json, os, shutil, sys

src_root, dest = sys.argv[1], sys.argv[2]
manifest = {}
installed = 0
skipped = []

for cat in sorted(os.listdir(src_root)):
    cat_dir = os.path.join(src_root, cat)
    if not os.path.isdir(cat_dir):
        continue
    for name in sorted(os.listdir(cat_dir)):
        src = os.path.join(cat_dir, name)
        if not os.path.isdir(src):
            continue
        dst = os.path.join(dest, name)
        # 이미 있는데 우리가 만든 게 아닌 것 같으면(SKILL.md 없음 등) 건드리지 않는다.
        if os.path.isdir(dst) and not os.path.exists(os.path.join(dst, 'SKILL.md')):
            skipped.append(name)
            continue
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        manifest[name] = cat
        installed += 1

with open(os.path.join(dest, '.mengto-manifest.json'), 'w', encoding='utf-8') as f:
    json.dump(manifest, f, ensure_ascii=False, indent=1)

print(f'✓ 설치 {installed}개')
if skipped:
    print(f'⚠ 건너뜀(이미 다른 내용 있음) {len(skipped)}개: {", ".join(skipped[:10])}')
PY

echo
echo "── 검색 스크립트 + 슬래시 명령 설치 ───────"
mkdir -p "$SCRIPTS_DIR" "$COMMANDS_DIR"
cp "$HERE/scripts/mengto-skills-list.py" "$SCRIPTS_DIR/mengto-skills-list.py"
cp "$HERE/commands/디자인.md" "$COMMANDS_DIR/디자인.md"
echo "✓ $SCRIPTS_DIR/mengto-skills-list.py"
echo "✓ $COMMANDS_DIR/디자인.md"

echo
echo "── 완료 ────────────────────────────────────"
echo "Claude Code 를 새로 시작한 뒤 다음을 써보세요:"
echo "  /디자인            — 전체 목록"
echo "  /디자인 다크모드    — 한국어 개념어 검색"
echo "  /디자인 아이폰      — 연상 검색(브랜드 → 디자인 언어)"
echo "  /디자인 전체보기    — 카테고리별 미리보기 갤러리"
