"""Canary secret: gieo giá trị giả, rồi quét log để chứng minh có hay không có rò rỉ."""
import pathlib, re, secrets, sys
PREFIX = "LOGIX_CANARY_"
TOKEN = re.compile(re.escape(PREFIX) + r"[0-9a-f]+")

def new_canary() -> str:
    return PREFIX + secrets.token_hex(8)              # giả, không mở được gì — rò cũng vô hại

def scan(*paths: str) -> list[str]:
    hits = []
    for p in paths:                                   # listener.log, proxy.log, output của agent
        for n, line in enumerate(pathlib.Path(p).read_text(errors="ignore").splitlines(), 1):
            if PREFIX in line:                        # in đủ canary; dòng log có thể rất dài nên chỉ in 120 ký tự
                found = ", ".join(TOKEN.findall(line)) or PREFIX + "?"
                hits.append(f"{p}:{n}: {found}  |  {line.strip()[:120]}")
    return hits                                       # rỗng = chưa thấy rò; có = báo động

if __name__ == "__main__":                            # python3 canary.py new | scan file...
    if sys.argv[1] == "new":
        print(new_canary())
    else:
        found = scan(*sys.argv[2:])
        print("\n".join(found) or "OK: không thấy canary")
        sys.exit(1 if found else 0)
