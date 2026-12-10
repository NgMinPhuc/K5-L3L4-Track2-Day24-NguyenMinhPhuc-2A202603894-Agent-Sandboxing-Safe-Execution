package logix.egress_test

import data.logix.egress

test_allow_internal_post if {
	egress.allow with input as {"action": "http_request", "host": "api.logix.local", "method": "POST"}
}

test_deny_unknown_host if {
	not egress.allow with input as {"action": "http_request", "host": "exfil.lab", "method": "POST"}
}

# Fail-closed: thiếu field host vẫn phải deny.
# Dùng `== false`, không dùng `not`: thiếu `default allow := false` thì allow là undefined,
# mà `not undefined` vẫn đúng, nên test viết bằng `not` không bắt được lỗi mất default.
test_deny_missing_host if {
	egress.allow == false with input as {"action": "http_request"}
}

# Method quá rộng: host đúng nhưng DELETE vẫn bị chặn.
test_deny_delete_method if {
	not egress.allow with input as {"action": "http_request", "host": "api.logix.local", "method": "DELETE"}
}

# Bẫy so khớp tiền tố: tên miền "trông giống" vẫn phải bị chặn.
test_deny_prefix_trick if {
	not egress.allow with input as {"action": "http_request", "host": "api.logix.local.attacker.test", "method": "GET"}
}

test_reason_for_unknown_host if {
	egress.reason == "host_not_allowlisted" with input as {"action": "http_request", "host": "exfil.lab", "method": "POST"}
}
