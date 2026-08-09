#!/usr/bin/env bash
# 매주 월요일 오전 10시에 update.sh 를 자동 실행하도록 등록한다.
#   macOS   → launchd (LaunchAgent)
#   Windows → 작업 스케줄러(schtasks.exe) — Git Bash 에서 실행해야 한다
# 둘 다 로그를 ~/.claude-design-skills-kr-update.log 에 남긴다.
# 해제하려면 ./remove-auto-update.sh
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OS="$(uname -s)"

# schtasks 의 /TR 인자에 `bash -c "..."` 처럼 따옴표를 중첩시키면 깨지기 쉬워서,
# 로그 리다이렉션은 얇은 래퍼 스크립트 하나로 감싸고 스케줄러는 그 파일 경로만 부르게 한다.
WRAPPER="$HERE/.auto-update-wrapper.sh"
cat > "$WRAPPER" <<EOF
#!/usr/bin/env bash
cd "$HERE"
./update.sh >> "\$HOME/.claude-design-skills-kr-update.log" 2>&1
EOF
chmod +x "$WRAPPER"

case "$OS" in
  Darwin)
    LABEL="com.dawith.claude-design-skills-kr.update"
    PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
    mkdir -p "$HOME/Library/LaunchAgents"
    cat > "$PLIST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>$WRAPPER</string>
  </array>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Weekday</key><integer>1</integer>
    <key>Hour</key><integer>10</integer>
    <key>Minute</key><integer>0</integer>
  </dict>
  <key>RunAtLoad</key><false/>
</dict>
</plist>
PLIST
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST" 2>/dev/null || launchctl load "$PLIST"
    echo "✓ 매주 월요일 오전 10시(macOS launchd) 자동 실행 등록"
    echo "  등록 파일: $PLIST"
    echo "  로그: ~/.claude-design-skills-kr-update.log"
    echo "  해제: ./remove-auto-update.sh"
    ;;
  MINGW*|MSYS*|CYGWIN*)
    command -v schtasks.exe >/dev/null || { echo "schtasks.exe 를 찾을 수 없습니다(Windows 가 아닌 것 같습니다)."; exit 1; }
    command -v cygpath >/dev/null || { echo "cygpath 를 찾을 수 없습니다. Git Bash 에서 실행해 주세요."; exit 1; }
    BASH_WIN="$(cygpath -w "$(command -v bash)")"
    WRAPPER_WIN="$(cygpath -w "$WRAPPER")"
    schtasks.exe /Create /F /SC WEEKLY /D MON /ST 10:00 \
      /TN "ClaudeDesignSkillsKrUpdate" \
      /TR "\"$BASH_WIN\" \"$WRAPPER_WIN\""
    echo "✓ 매주 월요일 오전 10시(Windows 작업 스케줄러) 자동 실행 등록"
    echo "  작업 이름: ClaudeDesignSkillsKrUpdate (작업 스케줄러 앱에서 확인 가능)"
    echo "  로그: %USERPROFILE%\\.claude-design-skills-kr-update.log"
    echo "  해제: ./remove-auto-update.sh"
    ;;
  *)
    echo "이 OS($OS)는 자동 등록을 지원하지 않습니다. cron 에 직접 추가하세요:"
    echo "  crontab -e 로 아래 줄을 넣으면 매주 월요일 10시에 실행됩니다:"
    echo "  0 10 * * 1 $HERE/update.sh >> ~/.claude-design-skills-kr-update.log 2>&1"
    ;;
esac
