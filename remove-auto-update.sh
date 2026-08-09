#!/usr/bin/env bash
# setup-auto-update.sh 로 등록한 자동 실행을 해제한다.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OS="$(uname -s)"

case "$OS" in
  Darwin)
    LABEL="com.dawith.claude-design-skills-kr.update"
    PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || launchctl unload "$PLIST" 2>/dev/null || true
    rm -f "$PLIST"
    echo "✓ 자동 실행 해제 (launchd)"
    ;;
  MINGW*|MSYS*|CYGWIN*)
    schtasks.exe /Delete /TN "ClaudeDesignSkillsKrUpdate" /F 2>/dev/null || true
    echo "✓ 자동 실행 해제 (작업 스케줄러)"
    ;;
  *)
    echo "cron 에 직접 등록했다면 'crontab -e' 로 해당 줄을 지우세요."
    ;;
esac

rm -f "$HERE/.auto-update-wrapper.sh"
