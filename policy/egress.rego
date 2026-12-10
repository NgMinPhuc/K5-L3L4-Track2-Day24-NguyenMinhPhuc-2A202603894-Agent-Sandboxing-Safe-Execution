# Allowlist egress của LogiX-VN (phần 3). Cú pháp Rego v1 (OPA 1.x).
package logix.egress

default allow := false

allowed_hosts := {"api.logix.local", "track.logix.local"}

allowed_methods := {"GET", "POST"}

host_allowed if input.host in allowed_hosts

allow if {
	input.action == "http_request"
	host_allowed
	input.method in allowed_methods
}

# Lý do từ chối, để ghi log cho dễ đọc.
reason := "host_not_allowlisted" if {
	input.action == "http_request"
	not host_allowed
}
