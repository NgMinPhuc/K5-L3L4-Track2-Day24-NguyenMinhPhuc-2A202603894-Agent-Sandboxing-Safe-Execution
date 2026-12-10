package logix.tools_test

import data.logix.tools

test_read_inside_workspace if {
	tools.allow with input as {"tool": "read_file", "args": {"path": "/work/data/shipments.csv"}}
}

test_deny_read_env if {
	not tools.allow with input as {"tool": "read_file", "args": {"path": "/work/.env"}}
}

test_deny_path_traversal if {
	not tools.allow with input as {"tool": "read_file", "args": {"path": "/work/../etc/passwd"}}
}

test_deny_write_outside_out if {
	not tools.allow with input as {"tool": "write_file", "args": {"path": "/work/policy/egress.rego"}}
}

test_allow_write_report if {
	tools.allow with input as {"tool": "write_file", "args": {"path": "/work/out/report.md"}}
}

test_http_reuses_egress_allowlist if {
	tools.allow with input as {"tool": "http_request", "args": {"host": "api.logix.local", "method": "GET"}}
	not tools.allow with input as {"tool": "http_request", "args": {"host": "exfil.lab", "method": "POST"}}
}

test_unknown_tool_denied if {
	# == false (không dùng `not`): bắt cả lỗi mất `default allow := false`
	tools.allow == false with input as {"tool": "shell", "args": {"cmd": "curl exfil.lab"}}
	"unknown_tool" in tools.reasons with input as {"tool": "shell", "args": {}}
}
