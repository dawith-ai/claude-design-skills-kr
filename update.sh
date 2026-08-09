#!/usr/bin/env bash
# install.sh 를 --prune 옵션으로 재실행하는 얇은 래퍼.
# MengTo/Skills 에 새로 추가된 스킬을 반영하고, 업스트림에서 사라진 스킬은
# (우리가 설치한 것만) 함께 정리한다.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec "$HERE/install.sh" --prune "$@"
