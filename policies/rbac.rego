package rbac

default allow = false

allow {
    input.user.role == "admin"
}

allow {
    input.user.role == "operator"
    input.action == "read"
}
