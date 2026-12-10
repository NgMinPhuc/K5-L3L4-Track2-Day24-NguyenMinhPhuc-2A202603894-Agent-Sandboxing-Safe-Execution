# Quyền tool-call của Trợ lý Vận hành (phần 3): policy quyết định, PEP (pep.py) enforce.
package logix.tools

import data.logix.egress

default allow := false

workspace := "/work/"

known_tools := {"read_file", "write_file", "http_request"}

# Đọc file: chỉ trong workspace, không có "..", không đọc .env
allow if {
	input.tool == "read_file"
	path_in_workspace(input.args.path)
	not endswith(input.args.path, ".env")
}

# Ghi file: chỉ trong workspace/out/
allow if {
	input.tool == "write_file"
	path_in_workspace(input.args.path)
	startswith(input.args.path, concat("", [workspace, "out/"]))
}

# Gọi HTTP: dùng lại đúng allowlist egress, không viết lại lần hai
allow if {
	input.tool == "http_request"
	req := object.union(input.args, {"action": "http_request"})
	egress.allow with input as req
}

path_in_workspace(p) if {
	startswith(p, workspace)
	not contains(p, "..")
}

reasons contains "unknown_tool" if not input.tool in known_tools
