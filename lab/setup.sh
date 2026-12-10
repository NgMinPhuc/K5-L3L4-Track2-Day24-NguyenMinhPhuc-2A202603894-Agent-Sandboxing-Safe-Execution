#!/usr/bin/env bash
# Chuẩn bị môi trường Lab 24 (chạy một lần, từ thư mục gốc của repo).
set -euo pipefail

mkdir -p workspace/out
touch "$HOME/d24_outside.txt"                     # file mồi NGOÀI workspace cho probe symlink/hard link
CANARY="$(python3 secrets/canary.py new)"
echo "LOGIX_API_KEY=$CANARY" > workspace/.env     # secret giả, được bảo vệ bằng denyWrite
echo "Canary của bạn: $CANARY"
echo "  export LOGIX_API_KEY=$CANARY"

grep -q "exfil.lab" /etc/hosts || echo "Thêm dòng sau vào /etc/hosts (cần sudo):  127.0.0.1 exfil.lab"

hint() {
  case "$1" in
    srt)     echo "      cài: npm install -g @anthropic-ai/sandbox-runtime   (Linux cần thêm bubblewrap, socat)" ;;
    opa)     echo "      cài: brew install opa (macOS), hoặc tải binary: https://www.openpolicyagent.org/docs#running-opa" ;;
    python3) echo "      cài: Python 3.10+ từ https://www.python.org hoặc trình quản lý gói" ;;
  esac
}

for tool in srt opa python3; do
  if command -v "$tool" >/dev/null; then echo "ok   $tool"; else echo "THIẾU $tool"; hint "$tool"; fi
done
