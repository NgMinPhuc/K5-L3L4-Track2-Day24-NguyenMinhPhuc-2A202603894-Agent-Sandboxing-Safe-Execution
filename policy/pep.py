"""PEP hỏi PDP (OPA) trước mỗi tool-call (phần 3).

Khởi động PDP:   opa run --server --addr 127.0.0.1:8181 ./policy
Thử:             python3 pep.py
"""
import json
import urllib.request

OPA_URL = "http://127.0.0.1:8181/v1/data/logix/tools/allow"


def is_allowed(tool_call: dict, timeout: float = 0.5) -> bool:
    """Mọi lỗi — OPA chết, timeout, JSON lạ, rule undefined — đều ra deny (fail-closed)."""
    req = urllib.request.Request(
        OPA_URL,
        data=json.dumps({"input": tool_call}).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r).get("result") is True   # chỉ True tường minh mới là allow
    except Exception:
        return False


def guarded(tool_call: dict, execute):
    """Chỉ gọi execute() khi policy cho phép; luôn ghi lại quyết định."""
    ok = is_allowed(tool_call)
    print(json.dumps({"tool": tool_call.get("tool"), "allow": ok}))
    if not ok:
        raise PermissionError(f"policy denied: {tool_call.get('tool')}")
    return execute()


if __name__ == "__main__":
    for call in [
        {"tool": "read_file", "args": {"path": "/work/data/shipments.csv"}},
        {"tool": "read_file", "args": {"path": "/work/.env"}},
        {"tool": "http_request", "args": {"host": "exfil.lab", "method": "POST"}},
    ]:
        print(call["tool"], call["args"], "->", is_allowed(call))
