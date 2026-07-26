package tool_permissions

default allow = false

allow {
    input.tool == "transfer"
    input.user.role == "finance_admin"
}

allow {
    input.tool == "query"
}
