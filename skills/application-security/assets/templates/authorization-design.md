# Authorization design

- Protected operations and resources:
- Policy model: RBAC / ABAC / ReBAC / capability / ACL / hybrid:
- Identity source and freshness:
- Tenant and ownership semantics:
- Policy enforcement point / decision point:

## Decision table

| Principal | Action | Resource/object | Tenant | Fields | Preconditions / delegation | Expected result | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |

## Policy composition and failure

- Deny-by-default rule and conflict precedence:
- Inheritance and privilege escalation review:
- Cache lifetime, consistency and revocation:
- Service outage/stale replica behavior:
- Cross-tenant non-interference property:
- Administrative and support paths:
- Risks / compensating controls / expiry:
- Decision and verification evidence:
