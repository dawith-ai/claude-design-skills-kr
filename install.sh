#!/usr/bin/env bash
# claude-design-skills-kr 설치/업데이트 스크립트
#
# 이 저장소는 MengTo/Skills(https://github.com/MengTo/Skills, MIT)를 원본 그대로
# 새로 내려받아 ~/.claude/skills/ 에 설치하고, 한국어 검색·연상 매칭·미리보기
# 갤러리 레이어(scripts/mengto-skills-list.py, commands/디자인.md)를 얹는다.
# 스킬 콘텐츠 자체는 이 저장소에 복사해 두지 않는다 — 항상 원본을 그대로 받는다.
#
# 재실행하면 그대로 업데이트다: MengTo/Skills 에 새로 추가된 스킬은 자동으로
# 같이 설치된다. --prune 을 주면, 예전에 이 스크립트가 설치했지만 지금은
# 업스트림에서 사라진 스킬을 정리한다(우리가 관리하는 매니페스트에 있던 것만
# 지운다 — 사용자가 직접 넣은 다른 스킬은 절대 건드리지 않는다).
set -euo pipefail

PRUNE=0
for arg in "$@"; do
  [ "$arg" = "--prune" ] && PRUNE=1
done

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
echo "── 스킬 동기화 (~/.claude/skills/) ────────"
mkdir -p "$SKILLS_DIR"
python3 - "$TMP/Skills/agent-skills" "$SKILLS_DIR" "$PRUNE" <<'PY'
import json, os, shutil, sys

src_root, dest, prune = sys.argv[1], sys.argv[2], sys.argv[3] == '1'
manifest_path = os.path.join(dest, '.mengto-manifest.json')

old_manifest = {}
if os.path.exists(manifest_path):
    with open(manifest_path, encoding='utf-8') as f:
        old_manifest = json.load(f)

new_manifest = {}
installed, updated, skipped = 0, 0, []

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
        was_new = name not in old_manifest
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        new_manifest[name] = cat
        if was_new:
            installed += 1
        else:
            updated += 1

removed = []
if prune:
    stale = set(old_manifest) - set(new_manifest)
    for name in sorted(stale):
        dst = os.path.join(dest, name)
        # 매니페스트에 있던(=우리가 설치한) 것만 지운다.
        if os.path.isdir(dst):
            shutil.rmtree(dst)
            removed.append(name)

with open(manifest_path, 'w', encoding='utf-8') as f:
    json.dump(new_manifest, f, ensure_ascii=False, indent=1)

print(f'✓ 신규 {installed}개 · 갱신 {updated}개' + (f' · 삭제(prune) {len(removed)}개' if prune else ''))
if removed:
    print(f'  삭제된 것: {", ".join(removed[:10])}')
if not prune and set(old_manifest) - set(new_manifest):
    stale_n = len(set(old_manifest) - set(new_manifest))
    print(f'ℹ 업스트림에서 사라진 것으로 보이는 스킬 {stale_n}개가 있습니다. 정리하려면 --prune 으로 다시 실행하세요.')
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
echo
echo "나중에 MengTo/Skills 에 스킬이 추가되면, 이 스크립트를 다시 실행하면 됩니다."
echo "(./update.sh 로도 같은 일을 합니다)"
