"""Lọc output của script trước khi agent dùng hoặc giao diện render (kênh 1 và kênh 6)."""
import re
ALLOWED_IMG_HOSTS = {"cdn.logix.local"}
IMG = re.compile(r"!\[[^\]]*\]\(\s*https?://([^/\s)]+)[^)]*\)")         # ![..](https://host/...)
REF = re.compile(r"^\s*\[[^\]]+\]:\s*https?://\S+.*$", re.M)            # link kiểu tham chiếu (EchoLeak)
SECRET = re.compile(r"LOGIX_CANARY_[0-9a-f]+|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}")

def sanitize(text: str) -> str:
    def image(m: re.Match) -> str:
        return m.group(0) if m.group(1).lower() in ALLOWED_IMG_HOSTS else "[ảnh đã chặn]"
    text = IMG.sub(image, text)                         # kênh 1: ảnh Markdown tự fetch
    text = REF.sub("[link tham chiếu đã chặn]", text)
    return SECRET.sub("[REDACTED]", text)               # kênh 6: secret lọt ra output
