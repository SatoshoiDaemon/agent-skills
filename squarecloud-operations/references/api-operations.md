# Generated REST operation inventory

**Retrieved:** 2026-12-13 (direct no-cache request)  
**OpenAPI:** 3.1.0 / API 14.92.0  
**SHA-256:** 7f42f7d5242db8fac7dc26d28d4194545f900139e54e46ee0c609636ccc1fe86  
**Operations:** 76  
**Source:** https://api.squarecloud.app/v2/openapi.json

This snapshot was generated from the provider OpenAPI contract. It is useful for discovery; the live contract remains authoritative. Request property names, required fields, path/query parameters, auth scope, success/error status, schema references, and example machine codes below were read from the retrieved schema. Follow the component schema reference for nested field details. Do not treat a response message as a stable code. Never print secrets from live responses.

## Route index

| Method | Path | Operation ID | Summary | Scope |
| --- | --- | --- | --- | --- |
| POST | /v2/ai/chat/completions | createAiChatCompletion | Create a chat completion | ai:chat |
| POST | /v2/ai/decisions | createAiDecision | Create a decision | ai:chat |
| POST | /v2/apps | postApps | Create a new application from an uploaded zip | apps:write |
| GET | /v2/apps/domains | getAppsDomains | List every domain configured across the account's applications | apps:read |
| GET | /v2/apps/load-balancers | getAppsLoadBalancers | List the account's custom-domain load balancers | apps:read |
| GET | /v2/apps/status | getAppsStatus | List runtime stats for every application | apps:read |
| GET | /v2/apps/{appId} | getAppByAppId | Get application information | apps:read |
| DELETE | /v2/apps/{appId} | deleteAppByAppId | Delete an application | apps:write |
| POST | /v2/apps/{appId}/commit | postAppCommitByAppId | Upload a file or zip to an application as a commit | apps:deploy |
| DELETE | /v2/apps/{appId}/deploy/github-app | deleteAppDeployGithubAppByAppId | Unlink the GitHub App repository from an application | apps:deploy |
| POST | /v2/apps/{appId}/deploy/github-app | postAppDeployGithubAppByAppId | Link a GitHub repository via the Square Cloud GitHub App | apps:deploy |
| POST | /v2/apps/{appId}/deploy/webhook | postAppDeployWebhookByAppId | Configure or remove the Git deploy webhook | apps:deploy |
| GET | /v2/apps/{appId}/deployments | getAppDeploymentsByAppId | List recent deploys for an application | apps:read |
| GET | /v2/apps/{appId}/deployments/current | getAppDeploymentsCurrentByAppId | Get current Git deploy configuration | apps:read |
| DELETE | /v2/apps/{appId}/envs | deleteAppEnvsByAppId | Remove specific environment variables | envs:write |
| GET | /v2/apps/{appId}/envs | getAppEnvsByAppId | Get the application's environment variables | envs:read |
| POST | /v2/apps/{appId}/envs | postAppEnvsByAppId | Merge new environment variables into the existing set | envs:write |
| PUT | /v2/apps/{appId}/envs | putAppEnvsByAppId | Replace the entire set of environment variables | envs:write |
| DELETE | /v2/apps/{appId}/files | deleteAppFilesByAppId | Delete a file from an application | files:write |
| GET | /v2/apps/{appId}/files | getAppFilesByAppId | List files in an application directory | files:read |
| PATCH | /v2/apps/{appId}/files | patchAppFilesByAppId | Rename or move a file within an application | files:write |
| PUT | /v2/apps/{appId}/files | putAppFilesByAppId | Create or replace a file in an application | files:write |
| GET | /v2/apps/{appId}/files/content | getAppFilesContentByAppId | Read a file from an application | files:read |
| GET | /v2/apps/{appId}/logs | getAppLogsByAppId | Get the most recent application logs | apps:read |
| GET | /v2/apps/{appId}/metrics | getAppMetricsByAppId | Get the application metrics history | apps:read |
| GET | /v2/apps/{appId}/network/analytics | getAppNetworkAnalyticsByAppId | Get edge analytics for the application's domains | apps:read |
| POST | /v2/apps/{appId}/network/custom | postAppNetworkCustomByAppId | Set or remove the application's custom domain | apps:write |
| GET | /v2/apps/{appId}/network/dns | getAppNetworkDnsByAppId | Get the DNS records required to attach the custom domain | apps:read |
| GET | /v2/apps/{appId}/network/errors | getAppNetworkErrorsByAppId | Get edge error breakdown for the application's domains | apps:read |
| GET | /v2/apps/{appId}/network/logs | getAppNetworkLogsByAppId | Get per-request edge logs for the application's domains | apps:read |
| GET | /v2/apps/{appId}/network/outbound | getAppNetworkOutboundByAppId | List who the application connected to in the last 15 minutes | apps:read |
| GET | /v2/apps/{appId}/network/performance | getAppNetworkPerformanceByAppId | Get edge and origin latency percentiles for the application's domains | apps:read |
| POST | /v2/apps/{appId}/network/purge_cache | postAppNetworkPurgeCacheByAppId | Purge the edge cache for the application's domains | apps:write |
| GET | /v2/apps/{appId}/realtime | getAppRealtimeByAppId | Open a Server-Sent Events stream of realtime application events | apps:read |
| POST | /v2/apps/{appId}/restart | postAppRestartByAppId | Restart an application | apps:control |
| GET | /v2/apps/{appId}/snapshots | getAppSnapshotsByAppId | List snapshots for an application | snapshots:read |
| POST | /v2/apps/{appId}/snapshots | postAppSnapshotsByAppId | Create a new snapshot of an application | snapshots:write |
| GET | /v2/apps/{appId}/snapshots/restore | getAppSnapshotsRestoreByAppId | Get the state of an application snapshot restore | snapshots:read |
| POST | /v2/apps/{appId}/snapshots/restore | postAppSnapshotsRestoreByAppId | Restore an application snapshot | snapshots:write |
| POST | /v2/apps/{appId}/start | postAppStartByAppId | Start an application | apps:control |
| GET | /v2/apps/{appId}/status | getAppStatusByAppId | Get runtime stats for an application | apps:read |
| POST | /v2/apps/{appId}/stop | postAppStopByAppId | Stop an application | apps:control |
| POST | /v2/databases | postDatabases | Create a new database | databases:write |
| GET | /v2/databases/status | getDatabasesStatus | List runtime stats for every database | databases:read |
| DELETE | /v2/databases/{databaseId} | deleteDatabaseByDatabaseId | Delete a database | databases:write |
| GET | /v2/databases/{databaseId} | getDatabaseByDatabaseId | Get database information | databases:read |
| PATCH | /v2/databases/{databaseId} | patchDatabaseByDatabaseId | Update a database's name or memory | databases:write |
| GET | /v2/databases/{databaseId}/credentials/certificate | getDatabaseCredentialsCertificateByDatabaseId | Download the TLS certificate for the database | databases:credentials |
| POST | /v2/databases/{databaseId}/credentials/reset | postDatabaseCredentialsResetByDatabaseId | Reset the database password or TLS certificate | databases:credentials |
| GET | /v2/databases/{databaseId}/metrics | getDatabaseMetricsByDatabaseId | Get the database metrics history | databases:read |
| GET | /v2/databases/{databaseId}/snapshots | getDatabaseSnapshotsByDatabaseId | List snapshots for a database | snapshots:read |
| POST | /v2/databases/{databaseId}/snapshots | postDatabaseSnapshotsByDatabaseId | Create a new snapshot of a database | snapshots:write |
| GET | /v2/databases/{databaseId}/snapshots/restore | getDatabaseSnapshotsRestoreByDatabaseId | Get the state of a database snapshot restore | snapshots:read |
| POST | /v2/databases/{databaseId}/snapshots/restore | postDatabaseSnapshotsRestoreByDatabaseId | Restore a database from a snapshot | snapshots:write |
| POST | /v2/databases/{databaseId}/start | postDatabaseStartByDatabaseId | Start a database | databases:write |
| GET | /v2/databases/{databaseId}/status | getDatabaseStatusByDatabaseId | Get runtime stats for a database | databases:read |
| POST | /v2/databases/{databaseId}/stop | postDatabaseStopByDatabaseId | Stop a database | databases:write |
| POST | /v2/git/webhook/{webhook} | postGitWebhookByWebhook | Receive a Git provider push webhook | not declared |
| GET | /v2/openapi.json | getOpenapi.json | Get the OpenAPI 3.1 schema for this API | not declared |
| GET | /v2/service/status | getServiceStatus | Get the aggregate platform and dependency status | not declared |
| GET | /v2/users/me | getUsersMe | Get the authenticated user's profile and resources | account:read |
| GET | /v2/users/snapshots | getUsersSnapshots | List the authenticated user's snapshots | snapshots:read |
| POST | /v2/workspaces | postWorkspaces | Create a new workspace | workspaces:manage |
| DELETE | /v2/workspaces | deleteWorkspaces | Delete a workspace owned by the authenticated user | workspaces:manage |
| GET | /v2/workspaces | getWorkspaces | List workspaces the authenticated user owns or belongs to | workspaces:manage |
| PATCH | /v2/workspaces | patchWorkspaces | Update a workspace | workspaces:manage |
| POST | /v2/workspaces/applications | postWorkspacesApplications | Share an application into a workspace | workspaces:manage |
| DELETE | /v2/workspaces/applications | deleteWorkspacesApplications | Remove a shared application from a workspace | workspaces:manage |
| POST | /v2/workspaces/databases | postWorkspacesDatabases | Share a database into a workspace | workspaces:manage |
| DELETE | /v2/workspaces/databases | deleteWorkspacesDatabases | Remove a shared database from a workspace | workspaces:manage |
| DELETE | /v2/workspaces/leave | deleteWorkspacesLeave | Leave a workspace the authenticated user belongs to | workspaces:manage |
| POST | /v2/workspaces/members | postWorkspacesMembers | Add a member to a workspace using an invite code | workspaces:manage |
| PATCH | /v2/workspaces/members | patchWorkspacesMembers | Change a member's role, deadline or alerts in a workspace | workspaces:manage |
| DELETE | /v2/workspaces/members | deleteWorkspacesMembers | Remove a member from a workspace | workspaces:manage |
| GET | /v2/workspaces/members/code | getWorkspacesMembersCode | Generate an invite code for the authenticated user | workspaces:manage |
| GET | /v2/workspaces/{workspaceId} | getWorkspaceByWorkspaceId | Get a single workspace | workspaces:manage |

## Request and response contracts

### POST /v2/ai/chat/completions

- **Operation ID:** createAiChatCompletion
- **Summary:** Create a chat completion
- **Auth scope:** ai:chat
- **Parameters:** none
- **Request body:** application/json: object; fields model, *messages, tools, tool_choice, max_completion_tokens, max_tokens, temperature, stop, stream, stream_options, reasoning_effort; type object (required)
- **Success responses:**
  - 200: The completion, in the OpenAI chat.completion shape. When the model calls one of YOUR tools, `finish_reason` is `tool_calls` and the message carries `tool_calls` instead of text. `…. application/json: object; fields id, object, created, model, choices, usage; type object
- **Error responses:**
  - 400: Malformed body (`invalid_json_body`, `invalid_messages`, `invalid_tools`, `invalid_tool_choice`, `invalid_temperature`, `invalid_max_tokens`, `invalid_stop`, `invalid_reasoning_eff…. application/json: #/components/schemas/OpenAIError; fields *error
  - 401: The API key was not recognized (`access_denied`).. application/json: #/components/schemas/OpenAIError; fields *error
  - 403: The account's plan does not include the public AI API (Standard and up, `upgrade_required`), the API key lacks the `ai:chat` scope (`missing_scope`), or the key is restricted to re…. application/json: #/components/schemas/OpenAIError; fields *error
  - 413: The request body is larger than this endpoint accepts (`payload_too_large`).. application/json: #/components/schemas/OpenAIError; fields *error
  - 429: Plan pacing or fair use: a request is already in flight (concurrent_limit_reached), the per-request delay has not elapsed (rate_limit_exceeded), the plan's daily fair-use allowance…. application/json: #/components/schemas/OpenAIError; fields *error
  - 500: Unexpected failure (`internal_server_error`).. application/json: #/components/schemas/OpenAIError; fields *error
  - 503: All model capacity is busy; retry shortly (`server_overloaded`, with `Retry-After: 2`). `daily_capacity_reached` means the AI Gateway's daily capacity is used up: try again later, …. application/json: #/components/schemas/OpenAIError; fields *error

### POST /v2/ai/decisions

- **Operation ID:** createAiDecision
- **Summary:** Create a decision
- **Auth scope:** ai:chat
- **Parameters:** none
- **Request body:** application/json: object; fields model, *state, *questions; type object (required)
- **Success responses:**
  - 200: One typed answer per question: `noul` (probability of yes), `choice` (the option, with `probabilities` per option) or `score` (a number on the scale, with `probabilities` per level…. application/json: object; fields id, object, created, model, answers, usage; type object
- **Error responses:**
  - 400: Malformed body (`invalid_json_body`, `invalid_state`, `invalid_questions`), media in `state` or a `box` question (`multimodal_not_supported`), the request exceeds your plan's conte…. application/json: #/components/schemas/OpenAIError; fields *error
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The account's plan does not include the AI Gateway (Standard and up, `upgrade_required`), the API key lacks the `ai:chat` scope (`missing_scope`), or the key is restricted to resou…. application/json: #/components/schemas/OpenAIError; fields *error
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: The same limits as the chat completions, shared with them: `concurrent_limit_reached`, `rate_limit_exceeded` (with `Retry-After`), `daily_spend_limit_reached`, `daily_limit_reached…. application/json: #/components/schemas/OpenAIError; fields *error
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: Every decision model is busy; retry shortly (`server_overloaded`, with `Retry-After: 2`). `daily_capacity_reached`: the AI Gateway's daily capacity is used up until it renews (`Ret…. application/json: #/components/schemas/OpenAIError; fields *error

### POST /v2/apps

- **Operation ID:** postApps
- **Summary:** Create a new application from an uploaded zip
- **Auth scope:** apps:write
- **Parameters:** none
- **Request body:** multipart/form-data: object; fields *file; type object (required)
- **Success responses:**
  - 200: Upload accepted and the application provisioned. `description` and `domain` are present only when set in `squarecloud.config`; `language` is the detected runtime with version; `ram…. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: The upload was rejected by validation or by the server it was sent to.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_FILE, INVALID_FILENAME, INSUFFICIENT_MEMORY, UPLOAD_ABORTED, CLUSTER_SELECTION_FAILED, EMPTY_RESPONSE, UPLOAD_FAILED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 413: Upload exceeded the 100 MB per-file limit.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: FILE_TOO_LARGE
  - 415: The request does not use `multipart/form-data`.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_CONTENT_TYPE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: Application provisioning is temporarily unavailable due to maintenance. `DATABASE_UNAVAILABLE` is also possible while the platform database is unavailable.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: CLUSTER_MAINTENANCE_TRY_LATER

### GET /v2/apps/domains

- **Operation ID:** getAppsDomains
- **Summary:** List every domain configured across the account's applications
- **Auth scope:** apps:read
- **Parameters:** none
- **Request body:** none
- **Success responses:**
  - 200: Flat list of configured domains. Empty array when the account has no web applications.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/load-balancers

- **Operation ID:** getAppsLoadBalancers
- **Summary:** List the account's custom-domain load balancers
- **Auth scope:** apps:read
- **Parameters:** none
- **Request body:** none
- **Success responses:**
  - 200: The plan's per-domain `limit` and the custom domains grouped by hostname; `balancers` is empty when no application has a custom domain.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/status

- **Operation ID:** getAppsStatus
- **Summary:** List runtime stats for every application
- **Auth scope:** apps:read
- **Parameters:** workspaceId (query): string
- **Request body:** none
- **Success responses:**
  - 200: Compact runtime stats for every application in the requested scope.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: Application or workspace not found.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND, WORKSPACE_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}

- **Operation ID:** getAppByAppId
- **Summary:** Get application information
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Application metadata.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### DELETE /v2/apps/{appId}

- **Operation ID:** deleteAppByAppId
- **Summary:** Delete an application
- **Auth scope:** apps:write
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Application deleted.. application/json: object; fields *status; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: Application not found or the delete operation failed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND, DELETE_FAILED
  - 409: A snapshot restore is running on the application. Nothing was deleted; retry once the restore finishes.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/apps/{appId}/commit

- **Operation ID:** postAppCommitByAppId
- **Summary:** Upload a file or zip to an application as a commit
- **Auth scope:** apps:deploy
- **Parameters:** appId (path, required): string, path (query): string
- **Request body:** multipart/form-data: object; fields *file; type object (required)
- **Success responses:**
  - 200: Commit accepted and applied.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The upload was rejected by validation or by the application's server.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_FILE, INVALID_FILENAME, INVALID_PATH, UPLOAD_ABORTED, COMMIT_FAILED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: A workspace Maintainer sent a restricted file on its own, or a zip holding nothing but restricted files. A workspace member whose role does not allow this gets `PERMISSION_DENIED`.…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: BLOCKED_PATH
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 409: A snapshot restore is running on this application; nothing was committed. Try again once it finishes.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS
  - 413: Upload exceeded the 100 MB per-file limit.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: FILE_TOO_LARGE
  - 415: Request is not `multipart/form-data`.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_CONTENT_TYPE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The node is under maintenance; nothing was committed. Try again in a few minutes. `DATABASE_UNAVAILABLE` is also possible while the platform database is unavailable.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: CLUSTER_MAINTENANCE_TRY_LATER

### DELETE /v2/apps/{appId}/deploy/github-app

- **Operation ID:** deleteAppDeployGithubAppByAppId
- **Summary:** Unlink the GitHub App repository from an application
- **Auth scope:** apps:deploy
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: GitHub App linkage removed.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The application has no GitHub App repository configured.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: GIT_NOT_CONFIGURED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The application does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/apps/{appId}/deploy/github-app

- **Operation ID:** postAppDeployGithubAppByAppId
- **Summary:** Link a GitHub repository via the Square Cloud GitHub App
- **Auth scope:** apps:deploy
- **Parameters:** appId (path, required): string
- **Request body:** application/json: object; fields *repositoryName, *repositoryBranch; type object (required)
- **Success responses:**
  - 200: Repository linked. `full_name` is the canonical `owner/name` GitHub reports, whatever case or form was sent.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: The request failed validation or the application already has a Git repository configured.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_REQUIRED_FIELDS, INVALID_BRANCH_LENGTH, GIT_ALREADY_CONFIGURED, BRANCH_NOT_FOUND
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The account has no usable GitHub connection, the repository is not covered by a Square Cloud GitHub App installation the caller's GitHub account holds, or that account lacks write …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: GITHUB_NOT_CONNECTED, REPOSITORY_NOT_AVAILABLE, REPOSITORY_PERMISSION_REQUIRED
  - 404: The application does not exist or is not owned by the caller, or the repository was not found.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND, REPOSITORY_NOT_FOUND
  - 409: Another application (of any account) already links the same (repository, branch) pair; its id is only echoed to its owner.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: REPOSITORY_BRANCH_ALREADY_CONFIGURED
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: Repository validation failed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: VALIDATION_FAILED
  - 502: GitHub could not confirm the branch, or the repository validation failed upstream. Retry.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: FAILED_TO_FETCH, VALIDATION_FAILED
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE
  - 504: GitHub repository validation timed out.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: VALIDATION_TIMEOUT

### POST /v2/apps/{appId}/deploy/webhook

- **Operation ID:** postAppDeployWebhookByAppId
- **Summary:** Configure or remove the Git deploy webhook
- **Auth scope:** apps:deploy
- **Parameters:** appId (path, required): string
- **Request body:** application/json: object; fields *access_token; type object (required)
- **Success responses:**
  - 200: Webhook configured (with `response.webhook`) or removed.. application/json: object; fields *status, response; type object
- **Error responses:**
  - 400: `access_token` does not match the accepted format, or is longer than 255 characters.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_ACCESS_TOKEN
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: Configuring from another country, browser or system than the session signed in from (or, when those cannot be compared, a sign-in over 24 hours old): sign in again. Removing never …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: REAUTH_REQUIRED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/deployments

- **Operation ID:** getAppDeploymentsByAppId
- **Summary:** List recent deploys for an application
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Recent deploys grouped by deploy attempt.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/deployments/current

- **Operation ID:** getAppDeploymentsCurrentByAppId
- **Summary:** Get current Git deploy configuration
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Current Git deploy configuration. Either `app` (GitHub App), `webhook`, or both may be present.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### DELETE /v2/apps/{appId}/envs

- **Operation ID:** deleteAppEnvsByAppId
- **Summary:** Remove specific environment variables
- **Auth scope:** envs:write
- **Parameters:** appId (path, required): string
- **Request body:** application/json: object; fields *envs; type object (required)
- **Success responses:**
  - 200: Remaining environment variables after removal. A key without `envs:read` gets an empty object.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: The request failed validation or the environment variables could not be persisted.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: STATIC_APP_ENV_NOT_SUPPORTED, INVALID_ENV_CONTENT, ENV_NAME_TOO_LONG
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 409: Another request is changing this application's environment variables right now (`ENV_BUSY`: try again), or the environment file has a value whose quotes never close (`ENV_FILE_UNPA…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ENV_BUSY, ENV_FILE_UNPARSEABLE
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/envs

- **Operation ID:** getAppEnvsByAppId
- **Summary:** Get the application's environment variables
- **Auth scope:** envs:read
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Environment variables as a `{ key: value }` map.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: The application is static, or the environment variables could not be loaded.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: STATIC_APP_ENV_NOT_SUPPORTED, READ_FAILED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/apps/{appId}/envs

- **Operation ID:** postAppEnvsByAppId
- **Summary:** Merge new environment variables into the existing set
- **Auth scope:** envs:write
- **Parameters:** appId (path, required): string
- **Request body:** application/json: object; fields *envs; type object (required)
- **Success responses:**
  - 200: The whole updated set. A key without `envs:read` gets back only the variables it sent in this request.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: The request failed validation or the environment variables could not be persisted.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: STATIC_APP_ENV_NOT_SUPPORTED, INVALID_ENV_CONTENT, TOO_MANY_ENV_VARS, ENV_NAME_TOO_LONG, ENV_CONTENT_TOO_LONG
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 409: Another request is changing this application's environment variables right now (`ENV_BUSY`: try again), or the environment file has a value whose quotes never close (`ENV_FILE_UNPA…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ENV_BUSY, ENV_FILE_UNPARSEABLE
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### PUT /v2/apps/{appId}/envs

- **Operation ID:** putAppEnvsByAppId
- **Summary:** Replace the entire set of environment variables
- **Auth scope:** envs:write
- **Parameters:** appId (path, required): string
- **Request body:** application/json: object; fields *envs; type object (required)
- **Success responses:**
  - 200: Environment variables replaced.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: The request failed validation or the environment variables could not be persisted.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: STATIC_APP_ENV_NOT_SUPPORTED, INVALID_ENV_CONTENT, TOO_MANY_ENV_VARS, ENV_NAME_TOO_LONG, ENV_CONTENT_TOO_LONG
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 409: Another request is changing this application's environment variables right now.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ENV_BUSY
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### DELETE /v2/apps/{appId}/files

- **Operation ID:** deleteAppFilesByAppId
- **Summary:** Delete a file from an application
- **Auth scope:** files:write
- **Parameters:** appId (path, required): string
- **Request body:** application/json: object; fields *path; type object (required)
- **Success responses:**
  - 200: File deleted.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: Path validation failed or the file could not be deleted.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_PATH, DELETE_FAILED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/files

- **Operation ID:** getAppFilesByAppId
- **Summary:** List files in an application directory
- **Auth scope:** files:read
- **Parameters:** appId (path, required): string, path (query): string
- **Request body:** none
- **Success responses:**
  - 200: Directory listing.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: Path validation failed, or the path is not a readable directory.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_PATH
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The path is inside a directory the file manager does not expose. A workspace member whose role does not allow this gets `PERMISSION_DENIED`. An API key can also get `MISSING_SCOPE`…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: BLOCKED_PATH
  - 404: The directory does not exist.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: FILE_NOT_FOUND
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### PATCH /v2/apps/{appId}/files

- **Operation ID:** patchAppFilesByAppId
- **Summary:** Rename or move a file within an application
- **Auth scope:** files:write
- **Parameters:** appId (path, required): string
- **Request body:** application/json: object; fields *path, *to; type object (required)
- **Success responses:**
  - 200: File renamed.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: Path validation failed or the rename operation failed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_PATH, RENAME_FAILED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### PUT /v2/apps/{appId}/files

- **Operation ID:** putAppFilesByAppId
- **Summary:** Create or replace a file in an application
- **Auth scope:** files:write
- **Parameters:** appId (path, required): string
- **Request body:** application/json: object; fields *path, *content, encoding; type object (required)
- **Success responses:**
  - 200: File written.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The path or content failed validation, or a parsed config field was rejected.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_CONTENT, INVALID_PATH, INVALID_DISPLAY_NAME, INVALID_DESCRIPTION, INVALID_MEMORY, INVALID_AUTORESTART, INVALID_SUBDOMAIN, SUBDOMAIN_REQUIRED, WRITE_FAILED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The write was blocked by the workspace's permission settings. A workspace member whose role does not allow this gets `PERMISSION_DENIED`. An API key can also get `MISSING_SCOPE` (l…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: BLOCKED_PATH
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: Write pace exceeded (10 writes per 5 seconds per user), or the config rewrite cooldown is active.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM
  - 500: Persisting the parsed config update failed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: SAVE_FAILED
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/files/content

- **Operation ID:** getAppFilesContentByAppId
- **Summary:** Read a file from an application
- **Auth scope:** files:read
- **Parameters:** appId (path, required): string, path (query, required): string, encoding (query): string [base64]
- **Request body:** none
- **Success responses:**
  - 200: The file. With `?encoding=base64`: `{ encoding: "base64", data }`. Without it (deprecated): `{ type: "Buffer", data: number[] }`.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: Path validation failed, or `encoding` is not `base64`.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_PATH, INVALID_ENCODING, READ_FAILED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The file does not exist at the given path.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: FILE_NOT_FOUND
  - 413: The file is larger than 10 MB, the most the file manager reads.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: FILE_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/logs

- **Operation ID:** getAppLogsByAppId
- **Summary:** Get the most recent application logs
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Concatenated log buffer.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: Logs could not be returned (application offline, not deployed yet, or a transient error).. application/json: #/components/schemas/ErrorBody; fields *status, code, message
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/metrics

- **Operation ID:** getAppMetricsByAppId
- **Summary:** Get the application metrics history
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string, range (query): string [24h, 7d]
- **Request body:** none
- **Success responses:**
  - 200: Array of metric points, newest first. Empty array when the application has no recent data.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: `range` is not 24h or 7d.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_PARAMETERS
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/network/analytics

- **Operation ID:** getAppNetworkAnalyticsByAppId
- **Summary:** Get edge analytics for the application's domains
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string, start (query, required): string, end (query, required): string, country (query): string, ip (query): string, path (query): string, status (query): string, os (query): string, browser (query): string, protocol (query): string, referer (query): string, provider (query): string, content_type (query): string, bot (query): string
- **Request body:** none
- **Success responses:**
  - 200: Aggregated edge analytics broken down by time, country, device, OS, browser, protocol, HTTP method, request path, referer, and client ASN — each as an array of buckets (`type` iden…. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: `start`/`end` are missing, malformed, invert the time range, or a drill-down filter is invalid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_TIME_RANGE, INVALID_FILTER
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: Cache miss rate limit exceeded (20 per 60s per owner, shared across the four network analytics endpoints).. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: Failed to fetch analytics from the edge provider.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UNABLE_TO_FETCH_ANALYTICS
  - 503: Edge analytics are temporarily unavailable and no recent cached copy exists for this window; retry in about a minute. `DATABASE_UNAVAILABLE` is also possible while the platform dat…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ANALYTICS_BUSY

### POST /v2/apps/{appId}/network/custom

- **Operation ID:** postAppNetworkCustomByAppId
- **Summary:** Set or remove the application's custom domain
- **Auth scope:** apps:write
- **Parameters:** appId (path, required): string
- **Request body:** application/json: object; fields *custom; type object (required)
- **Success responses:**
  - 200: Custom domain set or removed.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: Domain failed validation, is a Square Cloud domain, or the application is not a website (it has no subdomain).. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_DOMAIN, NOT_A_WEBSITE, RESERVED_DOMAIN
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: Attaching a domain on a plan that does not include custom domains, or the plan's load-balancer limit for this domain was reached. A workspace member whose role does not allow this …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UPGRADE_REQUIRED, LOAD_BALANCER_LIMIT_REACHED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 409: The domain is already attached to an application of another account, or to one this credential cannot reach.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DOMAIN_ALREADY_EXISTS
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 502: Domain attachment failed at the edge provider.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DNS_FAILED
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/network/dns

- **Operation ID:** getAppNetworkDnsByAppId
- **Summary:** Get the DNS records required to attach the custom domain
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: DNS records the user must add at their registrar. Each entry has a `type` (`txt` or `cname`), a `name`, a `value`, and an edge-provider `status` (e.g. `pending`, `pending_validatio…. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: The application does not have a custom domain attached.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: NO_CUSTOM_DOMAIN
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/network/errors

- **Operation ID:** getAppNetworkErrorsByAppId
- **Summary:** Get edge error breakdown for the application's domains
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string, start (query, required): string, end (query, required): string, include_4xx (query): string [true, false]
- **Request body:** none
- **Success responses:**
  - 200: Aggregated error breakdown: status-code summary, time-bucketed totals, top failing (method, path) tuples, and per-method breakdown. The status-code keys inside `timeseries[].bucket…. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: `start`/`end` are missing, malformed, or invert the time range.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_TIME_RANGE
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: Cache miss rate limit exceeded (20 per 60s per owner, shared across the four network analytics endpoints).. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: Failed to fetch errors from the edge provider.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UNABLE_TO_FETCH_ERRORS
  - 503: Edge analytics are temporarily unavailable and no recent cached copy exists for this window; retry in about a minute. `DATABASE_UNAVAILABLE` is also possible while the platform dat…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ANALYTICS_BUSY

### GET /v2/apps/{appId}/network/logs

- **Operation ID:** getAppNetworkLogsByAppId
- **Summary:** Get per-request edge logs for the application's domains
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string, start (query, required): string, end (query, required): string
- **Request body:** none
- **Success responses:**
  - 200: Per-request edge log entries.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: `start`/`end` are missing, malformed, or invert the time range.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_TIME_RANGE
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The active plan does not include analytics logs. Upgrade to Pro or Enterprise. An API key can also get `MISSING_SCOPE` (lacks this operation's scope) or `RESOURCE_NOT_ALLOWED` (res…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UPGRADE_REQUIRED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: Cache miss rate limit exceeded (20 per 60s per owner, shared across the four network analytics endpoints).. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: Failed to fetch logs from the edge provider.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UNABLE_TO_FETCH_ANALYTICS
  - 503: Edge analytics are temporarily unavailable and no recent cached copy exists for this window; retry in about a minute. `DATABASE_UNAVAILABLE` is also possible while the platform dat…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ANALYTICS_BUSY

### GET /v2/apps/{appId}/network/outbound

- **Operation ID:** getAppNetworkOutboundByAppId
- **Summary:** List who the application connected to in the last 15 minutes
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: The last 15 minutes of outbound connections.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 409: The capture of outbound connections is off on the application's node.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: OUTBOUND_UNAVAILABLE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: The node could not read the connections.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: OUTBOUND_FAILED
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/network/performance

- **Operation ID:** getAppNetworkPerformanceByAppId
- **Summary:** Get edge and origin latency percentiles for the application's domains
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string, start (query, required): string, end (query, required): string
- **Request body:** none
- **Success responses:**
  - 200: Latency percentiles plus per-country/per-edge-location breakdowns and the slowest paths. Empty object when the requested window is before the application's creation date.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: `start`/`end` are missing, malformed, or invert the time range.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_TIME_RANGE
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The active plan does not include performance analytics. Upgrade to Pro or Enterprise. An API key can also get `MISSING_SCOPE` (lacks this operation's scope) or `RESOURCE_NOT_ALLOWE…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UPGRADE_REQUIRED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: Cache miss rate limit exceeded (20 per 60s per owner, shared across the four network analytics endpoints).. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: Failed to fetch performance data from the edge provider.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UNABLE_TO_FETCH_PERFORMANCE
  - 503: Edge analytics are temporarily unavailable and no recent cached copy exists for this window; retry in about a minute. `DATABASE_UNAVAILABLE` is also possible while the platform dat…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ANALYTICS_BUSY

### POST /v2/apps/{appId}/network/purge_cache

- **Operation ID:** postAppNetworkPurgeCacheByAppId
- **Summary:** Purge the edge cache for the application's domains
- **Auth scope:** apps:write
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Cache purge submitted.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The application has no domain (a bot or worker): there is no edge cache to purge.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: NO_DOMAIN
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: Edge cache purge failed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PURGE_CACHE_FAILED
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/apps/{appId}/realtime

- **Operation ID:** getAppRealtimeByAppId
- **Summary:** Open a Server-Sent Events stream of realtime application events
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: SSE stream established. Content type is `text/event-stream`.. text/event-stream: string; type string
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: The user already has 5 concurrent realtime connections open (`REALTIME_MAX_CONNECTIONS`), or the application already has 30 across all users (`REALTIME_MAX_CONNECTIONS_APP`).. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: REALTIME_MAX_CONNECTIONS
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/apps/{appId}/restart

- **Operation ID:** postAppRestartByAppId
- **Summary:** Restart an application
- **Auth scope:** apps:control
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Action dispatched. Payload reflects the underlying operation result.. application/json: object; fields *status; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 409: The action was rejected. `code` carries the reason when one is known (already started or stopped, suspended, container missing, no disk space, port conflict, a snapshot restore run…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS, ACTION_FAILED, CONTAINER_ALREADY_STARTED, CONTAINER_ALREADY_STOPPED, CONTAINER_TEMPORARILY_SUSPENDED, CONTAINER_NOT_FOUND, CONTAINER_INSUFFICIENT_DISK_SPACE, CONTAINER_NETWORK_CONFLICT
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The application's node did not answer in time or could not be reached. The action may still run: check the status before retrying. `DATABASE_UNAVAILABLE` is also possible while the…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACTION_FAILED

### GET /v2/apps/{appId}/snapshots

- **Operation ID:** getAppSnapshotsByAppId
- **Summary:** List snapshots for an application
- **Auth scope:** snapshots:read
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Snapshot list for the application.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The snapshot listing could not be read from storage right now. The snapshots themselves are not affected: retry in about 30 seconds. `DATABASE_UNAVAILABLE` is also possible while t…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: SNAPSHOTS_UNAVAILABLE

### POST /v2/apps/{appId}/snapshots

- **Operation ID:** postAppSnapshotsByAppId
- **Summary:** Create a new snapshot of an application
- **Auth scope:** snapshots:write
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Snapshot created. `url` is a signed download URL valid for 1 hour, returned only to a caller that can read snapshots (a session, or a key with `snapshots:read`): a key without it g…. application/json: object; fields *status, *response; type object
  - 202: Snapshot is still generating and will appear in the snapshot listing on its own (typically within ~2min). Expected for large apps, not a failure — confirm completion via `GET /v2/a…. application/json: #/components/schemas/SnapshotProcessing; fields *status, *code; example codes: SNAPSHOT_PROCESSING
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The application was not found, or the snapshot capture failed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND, SNAPSHOT_FAILED
  - 409: A snapshot restore is running on the application; try again once it finishes.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS
  - 429: Rate limit hit. `code: KEEP_CALM` covers the short-term limits (1r/5s per user, 1r/3min per app) — clients should back off and retry. `code: DAILY_SNAPSHOTS_LIMIT_REACHED` means th…. application/json: schema available in live contract; example codes: KEEP_CALM, DAILY_SNAPSHOTS_LIMIT_REACHED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The node is under maintenance; try again in a few minutes. `DATABASE_UNAVAILABLE` is also possible while the platform database is unavailable.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: CLUSTER_MAINTENANCE_TRY_LATER

### GET /v2/apps/{appId}/snapshots/restore

- **Operation ID:** getAppSnapshotsRestoreByAppId
- **Summary:** Get the state of an application snapshot restore
- **Auth scope:** snapshots:read
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Restore state. Timestamps are Unix milliseconds.. application/json: #/components/schemas/SnapshotRestoreStateResult; fields *status, *response
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/apps/{appId}/snapshots/restore

- **Operation ID:** postAppSnapshotsRestoreByAppId
- **Summary:** Restore an application snapshot
- **Auth scope:** snapshots:write
- **Parameters:** appId (path, required): string
- **Request body:** application/json: object; fields *snapshotId, *versionId; type object (required)
- **Success responses:**
  - 200: Restore finished.. application/json: object; fields *status; type object
  - 202: The restore outlived the ~90s response deadline and keeps running in the background. Expected for large snapshots, not a failure: follow it with `GET /v2/apps/:appId/snapshots/rest…. application/json: #/components/schemas/SnapshotRestoreProcessing; fields *status, *code; example codes: SNAPSHOT_RESTORE_PROCESSING
- **Error responses:**
  - 400: One of `snapshotId` or `versionId` is missing or malformed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_PARAMETERS, INVALID_SNAPSHOT_ID, INVALID_VERSION_ID
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The application or the snapshot was not found (including another application's snapshot this credential cannot reach: a key restricted to other resources, or a workspace member), o…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND, SNAPSHOT_NOT_FOUND, SNAPSHOT_RESTORE_FAILED, SNAPSHOT_CORRUPT, RESTORE_INTERRUPTED, CONTAINER_NOT_FOUND
  - 409: A restore or a snapshot of this resource is already running: wait for it to finish, then try again. Or Square Shield suspends the application (`CONTAINER_TEMPORARILY_SUSPENDED`, re…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS, SNAPSHOT_IN_PROGRESS, CONTAINER_TEMPORARILY_SUSPENDED
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: Rate limit hit. `code: KEEP_CALM` covers the short-term limits (1r/60s per account, 1r/120s per application): back off and retry. `code: DAILY_RESTORES_LIMIT_REACHED` means the own…. application/json: schema available in live contract; example codes: KEEP_CALM, DAILY_RESTORES_LIMIT_REACHED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The node is under maintenance, or the snapshot storage could not be reached to check the snapshot (`SNAPSHOTS_UNAVAILABLE`: it is not gone); try again in a few minutes. `DATABASE_U…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: CLUSTER_MAINTENANCE_TRY_LATER, SNAPSHOTS_UNAVAILABLE

### POST /v2/apps/{appId}/start

- **Operation ID:** postAppStartByAppId
- **Summary:** Start an application
- **Auth scope:** apps:control
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Action dispatched. Payload reflects the underlying operation result.. application/json: object; fields *status; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 409: The action was rejected. `code` carries the reason when one is known (already started or stopped, suspended, container missing, no disk space, port conflict, a snapshot restore run…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS, ACTION_FAILED, CONTAINER_ALREADY_STARTED, CONTAINER_ALREADY_STOPPED, CONTAINER_TEMPORARILY_SUSPENDED, CONTAINER_NOT_FOUND, CONTAINER_INSUFFICIENT_DISK_SPACE, CONTAINER_NETWORK_CONFLICT
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The application's node did not answer in time or could not be reached. The action may still run: check the status before retrying. `DATABASE_UNAVAILABLE` is also possible while the…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACTION_FAILED

### GET /v2/apps/{appId}/status

- **Operation ID:** getAppStatusByAppId
- **Summary:** Get runtime stats for an application
- **Auth scope:** apps:read
- **Parameters:** appId (path, required): string, rawData (query): string [true, false]
- **Request body:** none
- **Success responses:**
  - 200: Runtime stats for the application.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: Application or workspace not found.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND, WORKSPACE_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/apps/{appId}/stop

- **Operation ID:** postAppStopByAppId
- **Summary:** Stop an application
- **Auth scope:** apps:control
- **Parameters:** appId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Action dispatched. Payload reflects the underlying operation result.. application/json: object; fields *status; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The target application could not be found, or the caller is not a member of the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: APP_NOT_FOUND
  - 409: The action was rejected. `code` carries the reason when one is known (already started or stopped, suspended, container missing, no disk space, port conflict, a snapshot restore run…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS, ACTION_FAILED, CONTAINER_ALREADY_STARTED, CONTAINER_ALREADY_STOPPED, CONTAINER_TEMPORARILY_SUSPENDED, CONTAINER_NOT_FOUND, CONTAINER_INSUFFICIENT_DISK_SPACE, CONTAINER_NETWORK_CONFLICT
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The application's node did not answer in time or could not be reached. The action may still run: check the status before retrying. `DATABASE_UNAVAILABLE` is also possible while the…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACTION_FAILED

### POST /v2/databases

- **Operation ID:** postDatabases
- **Summary:** Create a new database
- **Auth scope:** databases:write
- **Parameters:** none
- **Request body:** application/json: object; fields *name, *memory, *type, *version; type object (required)
- **Success responses:**
  - 200: Database created. The returned `password` and `certificate` are shown only once — store them securely.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: The request failed input validation, the user has insufficient memory, or the database could not be provisioned. A failed provisioning keeps nothing, so retrying is safe.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_NAME, INVALID_DATABASE_TYPE, INVALID_DATABASE_VERSION, INVALID_MEMORY, INSUFFICIENT_MEMORY, CLUSTER_SELECTION_FAILED, DATABASE_CREATION_FAILED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The active plan does not include databases. Upgrade to Standard, Pro, or Enterprise. An API key can also get `MISSING_SCOPE` (lacks this operation's scope) or `RESOURCE_NOT_ALLOWED…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UPGRADE_REQUIRED
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: Provisioning returned an incomplete response.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_CREATION_FAILED
  - 503: Database provisioning is temporarily unavailable due to maintenance. `DATABASE_UNAVAILABLE` is also possible while the platform database is unavailable.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: CLUSTER_MAINTENANCE_TRY_LATER

### GET /v2/databases/status

- **Operation ID:** getDatabasesStatus
- **Summary:** List runtime stats for every database
- **Auth scope:** databases:read
- **Parameters:** workspaceId (query): string
- **Request body:** none
- **Success responses:**
  - 200: Compact runtime stats for every database in the requested scope.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: Database or workspace not found.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND, WORKSPACE_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### DELETE /v2/databases/{databaseId}

- **Operation ID:** deleteDatabaseByDatabaseId
- **Summary:** Delete a database
- **Auth scope:** databases:write
- **Parameters:** databaseId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Database deleted.. application/json: object; fields *status; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The database does not exist, is not owned by the caller, or the delete operation failed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND, DELETE_FAILED
  - 409: A snapshot restore or a version upgrade is running on the database. Nothing was deleted; retry once it finishes.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS, UPGRADE_IN_PROGRESS
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/databases/{databaseId}

- **Operation ID:** getDatabaseByDatabaseId
- **Summary:** Get database information
- **Auth scope:** databases:read
- **Parameters:** databaseId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Database metadata.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The database does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### PATCH /v2/databases/{databaseId}

- **Operation ID:** patchDatabaseByDatabaseId
- **Summary:** Update a database's name or memory
- **Auth scope:** databases:write
- **Parameters:** databaseId (path, required): string
- **Request body:** application/json: object; fields name, ram; type object (required)
- **Success responses:**
  - 200: Database updated.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: No fields were provided, or the new value failed validation.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: NO_UPDATE_DATA, INVALID_NAME, INVALID_MEMORY
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The database does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND
  - 409: The database is being upgraded or restored from a snapshot. Nothing was changed; try again once it finishes.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UPGRADE_IN_PROGRESS, RESTORE_IN_PROGRESS
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: The memory update could not be applied or confirmed. Retrying with the same `ram` settles it; until then the account counts the larger of the two sizes.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/databases/{databaseId}/credentials/certificate

- **Operation ID:** getDatabaseCredentialsCertificateByDatabaseId
- **Summary:** Download the TLS certificate for the database
- **Auth scope:** databases:credentials
- **Parameters:** databaseId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Base64-encoded PEM: private key followed by the certificate.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: Database is not running, or the certificate could not be read.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_RUNNING, READ_FAILED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The database does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/databases/{databaseId}/credentials/reset

- **Operation ID:** postDatabaseCredentialsResetByDatabaseId
- **Summary:** Reset the database password or TLS certificate
- **Auth scope:** databases:credentials
- **Parameters:** databaseId (path, required): string
- **Request body:** application/json: object; fields *reset; type object (required)
- **Success responses:**
  - 200: Reset completed.. application/json: object; fields *status, response; type object
- **Error responses:**
  - 400: Invalid reset type or the database is not running.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_RESET_TYPE, DATABASE_NOT_RUNNING
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The database does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND
  - 409: The database is being upgraded or restored from a snapshot. Nothing was rotated; try again once it finishes.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UPGRADE_IN_PROGRESS, RESTORE_IN_PROGRESS
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: The credential rotation was rejected.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESET_FAILED
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/databases/{databaseId}/metrics

- **Operation ID:** getDatabaseMetricsByDatabaseId
- **Summary:** Get the database metrics history
- **Auth scope:** databases:read
- **Parameters:** databaseId (path, required): string, range (query): string [24h, 7d]
- **Request body:** none
- **Success responses:**
  - 200: Array of metric points, newest first. Empty when the database has no recent data.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: `range` is not 24h or 7d.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_PARAMETERS
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The database does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/databases/{databaseId}/snapshots

- **Operation ID:** getDatabaseSnapshotsByDatabaseId
- **Summary:** List snapshots for a database
- **Auth scope:** snapshots:read
- **Parameters:** databaseId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Snapshot list.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The database does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The snapshot listing could not be read from storage right now. The snapshots themselves are not affected: retry in about 30 seconds. `DATABASE_UNAVAILABLE` is also possible while t…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: SNAPSHOTS_UNAVAILABLE

### POST /v2/databases/{databaseId}/snapshots

- **Operation ID:** postDatabaseSnapshotsByDatabaseId
- **Summary:** Create a new snapshot of a database
- **Auth scope:** snapshots:write
- **Parameters:** databaseId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Snapshot created. `url` is a signed download URL valid for 1 hour, returned only to a caller that can read snapshots (a session, or a key with `snapshots:read`): a key without it g…. application/json: object; fields *status, *response; type object
  - 202: Snapshot is still generating and will appear in the snapshot listing on its own (typically within ~2min). Expected for large databases, not a failure — confirm completion via `GET …. application/json: #/components/schemas/SnapshotProcessing; fields *status, *code; example codes: SNAPSHOT_PROCESSING
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The database is not owned by the caller, or the snapshot could not be captured.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND, SNAPSHOT_FAILED
  - 409: A snapshot restore or a version upgrade is running on the database; try again once it finishes.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS, UPGRADE_IN_PROGRESS
  - 429: Rate limit hit. `code: KEEP_CALM` covers the short-term limits (1r/5s per user, 1r/3min per database) — clients should back off and retry. `code: DAILY_SNAPSHOTS_LIMIT_REACHED` mea…. application/json: schema available in live contract; example codes: KEEP_CALM, DAILY_SNAPSHOTS_LIMIT_REACHED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The node is under maintenance; try again in a few minutes. `DATABASE_UNAVAILABLE` is also possible while the platform database is unavailable.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: CLUSTER_MAINTENANCE_TRY_LATER

### GET /v2/databases/{databaseId}/snapshots/restore

- **Operation ID:** getDatabaseSnapshotsRestoreByDatabaseId
- **Summary:** Get the state of a database snapshot restore
- **Auth scope:** snapshots:read
- **Parameters:** databaseId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Restore state. Timestamps are Unix milliseconds.. application/json: #/components/schemas/SnapshotRestoreStateResult; fields *status, *response
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The database does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/databases/{databaseId}/snapshots/restore

- **Operation ID:** postDatabaseSnapshotsRestoreByDatabaseId
- **Summary:** Restore a database from a snapshot
- **Auth scope:** snapshots:write
- **Parameters:** databaseId (path, required): string
- **Request body:** application/json: object; fields *snapshotId, *versionId; type object (required)
- **Success responses:**
  - 200: Restore finished.. application/json: object; fields *status; type object
  - 202: The restore outlived the ~90s response deadline and keeps running in the background. Expected for large snapshots, not a failure: follow it with `GET /v2/databases/:databaseId/snap…. application/json: #/components/schemas/SnapshotRestoreProcessing; fields *status, *code; example codes: SNAPSHOT_RESTORE_PROCESSING
- **Error responses:**
  - 400: Snapshot restore input validation failed or the snapshot type does not match the database.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_PARAMETERS, INVALID_SNAPSHOT_ID, INVALID_VERSION_ID, SNAPSHOT_DATABASE_MISMATCH
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The snapshot does not exist (or belongs to another database this credential cannot reach: a key restricted to other resources, or a workspace member), the database is not owned by …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: SNAPSHOT_NOT_FOUND, DATABASE_NOT_FOUND, SNAPSHOT_RESTORE_FAILED, SNAPSHOT_CORRUPT, RESTORE_INTERRUPTED, CONTAINER_NOT_FOUND
  - 409: A restore or a snapshot of this resource is already running, or the database is being moved to a new version (`UPGRADE_IN_PROGRESS`, nothing restored). Wait for it to finish, then …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS, SNAPSHOT_IN_PROGRESS, UPGRADE_IN_PROGRESS
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: Rate limit hit. `code: KEEP_CALM` covers the short-term limits (1r/60s per account, 1r/120s per database): back off and retry. `code: DAILY_RESTORES_LIMIT_REACHED` means the owner …. application/json: schema available in live contract; example codes: KEEP_CALM, DAILY_RESTORES_LIMIT_REACHED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The node is under maintenance, or the snapshot storage could not be reached to check the snapshot (`SNAPSHOTS_UNAVAILABLE`: it is not gone); try again in a few minutes. `DATABASE_U…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: CLUSTER_MAINTENANCE_TRY_LATER, SNAPSHOTS_UNAVAILABLE

### POST /v2/databases/{databaseId}/start

- **Operation ID:** postDatabaseStartByDatabaseId
- **Summary:** Start a database
- **Auth scope:** databases:write
- **Parameters:** databaseId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Action dispatched. Payload reflects the underlying operation result.. application/json: object; fields *status; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The database does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND
  - 409: The action was rejected. `code` carries the reason when one is known (already started or stopped, container missing, no disk space, port conflict, a snapshot restore running), else…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS, ACTION_FAILED, CONTAINER_ALREADY_STARTED, CONTAINER_ALREADY_STOPPED, CONTAINER_NOT_FOUND, CONTAINER_INSUFFICIENT_DISK_SPACE, CONTAINER_NETWORK_CONFLICT
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The database's node did not answer in time or could not be reached. The action may still run: check the status before retrying. `DATABASE_UNAVAILABLE` is also possible while the pl…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACTION_FAILED

### GET /v2/databases/{databaseId}/status

- **Operation ID:** getDatabaseStatusByDatabaseId
- **Summary:** Get runtime stats for a database
- **Auth scope:** databases:read
- **Parameters:** databaseId (path, required): string, rawData (query): string [true, false]
- **Request body:** none
- **Success responses:**
  - 200: Runtime stats for the database.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: Database or workspace not found.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND, WORKSPACE_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/databases/{databaseId}/stop

- **Operation ID:** postDatabaseStopByDatabaseId
- **Summary:** Stop a database
- **Auth scope:** databases:write
- **Parameters:** databaseId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Action dispatched. Payload reflects the underlying operation result.. application/json: object; fields *status; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `PERMISSION_DENIED` when the workspace member's role does not allow this operation; `MISSING_SCOPE` / `RESOURCE_NOT_ALLOWED` when the API key lacks the scope or does not cover the …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PERMISSION_DENIED, MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The database does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_NOT_FOUND
  - 409: The action was rejected. `code` carries the reason when one is known (already started or stopped, container missing, no disk space, port conflict, a snapshot restore running), else…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESTORE_IN_PROGRESS, ACTION_FAILED, CONTAINER_ALREADY_STARTED, CONTAINER_ALREADY_STOPPED, CONTAINER_NOT_FOUND, CONTAINER_INSUFFICIENT_DISK_SPACE, CONTAINER_NETWORK_CONFLICT
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The database's node did not answer in time or could not be reached. The action may still run: check the status before retrying. `DATABASE_UNAVAILABLE` is also possible while the pl…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACTION_FAILED

### POST /v2/git/webhook/{webhook}

- **Operation ID:** postGitWebhookByWebhook
- **Summary:** Receive a Git provider push webhook
- **Auth scope:** not declared in operation
- **Parameters:** webhook (path, required): string, branch (query): string, restart (query): string [true, false]
- **Request body:** application/json: object; fields *repository, *ref, after, deleted; type object (required)
- **Success responses:**
  - 200: The deploy was queued. It is only answered after the job is stored.. text/plain: string; type string
  - 202: Received but not queued, and the 15-second rate limit is not spent: the pushed branch does not match the webhook's `branch`, the push is for a tag or another non-branch ref (`GIT_R…. text/plain: string; type string
- **Error responses:**
  - 400: The webhook URL or the payload is invalid. Nothing was queued.. text/plain: string; type string
  - 404: The webhook ID is not linked to any application. Nothing was queued.. text/plain: string; type string
  - 413: The payload is larger than 25MB. Nothing was queued.. text/plain: string; type string
  - 415: Content-Type is not `application/json`. Nothing was queued.. text/plain: string; type string
  - 429: The caller hit this endpoint's own cooldown.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The push was valid but could not be queued (temporary failure). Nothing was deployed: redeliver it from the provider or push again. `DATABASE_UNAVAILABLE` is also possible while th…. text/plain: string; type string

### GET /v2/openapi.json

- **Operation ID:** getOpenapi.json
- **Summary:** Get the OpenAPI 3.1 schema for this API
- **Auth scope:** not declared in operation
- **Parameters:** none
- **Request body:** none
- **Success responses:**
  - 200: OpenAPI 3.1 document for this API.. application/json: object; type object
- **Error responses:**
  - 304: The cached copy held by the client is still current.. no body schema
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/service/status

- **Operation ID:** getServiceStatus
- **Summary:** Get the aggregate platform and dependency status
- **Auth scope:** not declared in operation
- **Parameters:** none
- **Request body:** none
- **Success responses:**
  - 200: Current status. `status`/`message` describe Square Cloud itself, `services` are Square-run, `dependencies` are third parties.. application/json: object; fields *status, *message, checked_at, stale, services, dependencies, incidents, components; type object
- **Error responses:**
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/users/me

- **Operation ID:** getUsersMe
- **Summary:** Get the authenticated user's profile and resources
- **Auth scope:** account:read
- **Parameters:** none
- **Request body:** none
- **Success responses:**
  - 200: User profile, plan, memory budget, and the user's applications and databases.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 429: The authenticated user or API key exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/users/snapshots

- **Operation ID:** getUsersSnapshots
- **Summary:** List the authenticated user's snapshots
- **Auth scope:** snapshots:read
- **Parameters:** scope (query): string [applications, databases]
- **Request body:** none
- **Success responses:**
  - 200: Snapshot list for the requested scope.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: The `scope` query parameter is not one of the allowed values.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_SCOPE
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 402: Listing snapshots requires a paid subscription.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UPGRADE_REQUIRED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 429: The user exceeded the cache-miss rate limit (3 calls per 60s).. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The snapshot listing could not be read from storage right now. The snapshots themselves are not affected: retry in about 30 seconds. `DATABASE_UNAVAILABLE` is also possible while t…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: SNAPSHOTS_UNAVAILABLE

### POST /v2/workspaces

- **Operation ID:** postWorkspaces
- **Summary:** Create a new workspace
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** application/json: object; fields *name; type object (required)
- **Success responses:**
  - 200: Workspace created.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: The name failed validation, the workspace quota was reached, or the workspace could not be created.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_NAME, WORKSPACE_LIMIT_REACHED, WORKSPACE_CREATION_FAILED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The active plan does not include workspaces. Upgrade to Standard, Pro, or Enterprise. An API key can also get `MISSING_SCOPE` (lacks this operation's scope) or `RESOURCE_NOT_ALLOWE…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: UPGRADE_REQUIRED
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### DELETE /v2/workspaces

- **Operation ID:** deleteWorkspaces
- **Summary:** Delete a workspace owned by the authenticated user
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** application/json: object; fields *workspaceId; type object (required)
- **Success responses:**
  - 200: Workspace deleted.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The `workspaceId` is missing or malformed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_ID
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The API key is restricted to a set of resources that does not cover this workspace. An API key can also get `MISSING_SCOPE` (lacks this operation's scope) or `RESOURCE_NOT_ALLOWED`…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESOURCE_NOT_ALLOWED
  - 404: No workspace with that id is owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: WORKSPACE_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/workspaces

- **Operation ID:** getWorkspaces
- **Summary:** List workspaces the authenticated user owns or belongs to
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** none
- **Success responses:**
  - 200: Workspace list. Empty array when the user has no workspaces.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### PATCH /v2/workspaces

- **Operation ID:** patchWorkspaces
- **Summary:** Update a workspace
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** application/json: object; fields *workspaceId, name, icon; type object (required)
- **Success responses:**
  - 200: Workspace updated.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 400: The `workspaceId`, `name` or `icon` is malformed, or neither `name` nor `icon` was sent.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_ID, INVALID_NAME, INVALID_ICON, INVALID_INPUT
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The API key is restricted to a set of resources that does not cover this workspace. An API key can also get `MISSING_SCOPE` (lacks this operation's scope) or `RESOURCE_NOT_ALLOWED`…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESOURCE_NOT_ALLOWED
  - 404: No workspace with that id is owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: WORKSPACE_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/workspaces/applications

- **Operation ID:** postWorkspacesApplications
- **Summary:** Share an application into a workspace
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** application/json: object; fields *workspaceId, appId, appIds; type object (required)
- **Success responses:**
  - 200: Application shared into the workspace.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The `workspaceId` is missing, `appIds` is not a list of 1 to 20 ids (or came with `appId`), the application limit was reached, or every app is already shared into this workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_ID, INVALID_APP_IDS, APP_ALREADY_IN_WORKSPACE, APPLICATIONS_LIMIT_REACHED, APP_NOT_FOUND
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The API key is restricted to a set of resources that does not include this application. An API key can also get `MISSING_SCOPE` (lacks this operation's scope) or `RESOURCE_NOT_ALLO…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESOURCE_NOT_ALLOWED
  - 404: Workspace or application not found, or the caller is not the workspace owner.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: WORKSPACE_NOT_FOUND, APP_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### DELETE /v2/workspaces/applications

- **Operation ID:** deleteWorkspacesApplications
- **Summary:** Remove a shared application from a workspace
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** application/json: object; fields *workspaceId, *appId; type object (required)
- **Success responses:**
  - 200: Application removed from the workspace.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The `workspaceId` or `appId` is missing, the app is not in the workspace, or the remove operation failed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_ID, APP_NOT_FOUND
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The API key is restricted to a set of resources that does not include this application. An API key can also get `MISSING_SCOPE` (lacks this operation's scope) or `RESOURCE_NOT_ALLO…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESOURCE_NOT_ALLOWED
  - 404: The workspace does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: WORKSPACE_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/workspaces/databases

- **Operation ID:** postWorkspacesDatabases
- **Summary:** Share a database into a workspace
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** application/json: object; fields *workspaceId, databaseId, databaseIds; type object (required)
- **Success responses:**
  - 200: Database shared into the workspace.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The `workspaceId` is missing, `databaseIds` is not a list of 1 to 20 ids (or came with `databaseId`, or neither came), the database limit was reached, or every database is already …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_ID, INVALID_DATABASE_IDS, DATABASE_ALREADY_IN_WORKSPACE, DATABASES_LIMIT_REACHED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The API key is restricted to a set of resources that does not include this database, or lacks the database scopes the workspace members would gain. An API key can also get `MISSING…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESOURCE_NOT_ALLOWED, SCOPE_NOT_GRANTABLE
  - 404: Workspace or database not found, or the caller is not the workspace owner.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: WORKSPACE_NOT_FOUND, DATABASE_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### DELETE /v2/workspaces/databases

- **Operation ID:** deleteWorkspacesDatabases
- **Summary:** Remove a shared database from a workspace
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** application/json: object; fields *workspaceId, *databaseId; type object (required)
- **Success responses:**
  - 200: Database removed from the workspace.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The `workspaceId` or `databaseId` is missing, or the database is not in the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_ID, DATABASE_NOT_FOUND
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The API key is restricted to a set of resources that does not include this database. An API key can also get `MISSING_SCOPE` (lacks this operation's scope) or `RESOURCE_NOT_ALLOWED…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESOURCE_NOT_ALLOWED
  - 404: The workspace does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: WORKSPACE_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### DELETE /v2/workspaces/leave

- **Operation ID:** deleteWorkspacesLeave
- **Summary:** Leave a workspace the authenticated user belongs to
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** application/json: object; fields *workspaceId; type object (required)
- **Success responses:**
  - 200: Membership removed.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The `workspaceId` is missing or the caller is the workspace owner.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_ID, CANNOT_LEAVE_OWNER
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The workspace does not exist or the caller is not a member.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: WORKSPACE_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### POST /v2/workspaces/members

- **Operation ID:** postWorkspacesMembers
- **Summary:** Add a member to a workspace using an invite code
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** application/json: object; fields *workspaceId, *code, *group, expires_at; type object (required)
- **Success responses:**
  - 200: Member added.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The `workspaceId` is missing, the invite code is invalid, the role is invalid, the workspace's member quota has been reached, or the member is already in the workspace.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_ID, INVALID_CODE, CANNOT_INVITE_OWNER, INVALID_GROUP, INVALID_EXPIRES_AT, MEMBERS_LIMIT_REACHED, MEMBER_ALREADY_ADDED
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The API key does not cover every application in the workspace, or does not hold the scopes the requested role would grant. With a session, another country, browser or system than t…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESOURCE_NOT_ALLOWED, SCOPE_NOT_GRANTABLE, REAUTH_REQUIRED
  - 404: The workspace does not exist or is not owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: WORKSPACE_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### PATCH /v2/workspaces/members

- **Operation ID:** patchWorkspacesMembers
- **Summary:** Change a member's role, deadline or alerts in a workspace
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** application/json: object; fields *workspaceId, *memberId, group, expires_at, alerts; type object (required)
- **Success responses:**
  - 200: Member updated.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The `workspaceId` is missing, nothing to change was sent (`INVALID_GROUP`), the role or `expires_at` is invalid, `alerts` is not a boolean (`INVALID_INPUT`), or the owner tried to …. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_ID, CANNOT_EDIT_OWNER, INVALID_GROUP, INVALID_INPUT, INVALID_EXPIRES_AT
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The API key does not cover every application in the workspace, or does not hold the scopes the requested role would grant, or the scopes of the role of a member whose deadline it e…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESOURCE_NOT_ALLOWED, SCOPE_NOT_GRANTABLE, REAUTH_REQUIRED
  - 404: The workspace does not exist or is not owned by the caller (also what a member gets for anything but turning their own `alerts` off, `alerts: true` included: only the owner turns t…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: WORKSPACE_NOT_FOUND, MEMBER_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### DELETE /v2/workspaces/members

- **Operation ID:** deleteWorkspacesMembers
- **Summary:** Remove a member from a workspace
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** application/json: object; fields *workspaceId, *memberId; type object (required)
- **Success responses:**
  - 200: Member removed.. application/json: object; fields *status; type object
- **Error responses:**
  - 400: The `workspaceId` is malformed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INVALID_ID
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: The API key is restricted to a set of resources that does not cover this workspace. An API key can also get `MISSING_SCOPE` (lacks this operation's scope) or `RESOURCE_NOT_ALLOWED`…. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: RESOURCE_NOT_ALLOWED
  - 404: `memberId` is missing or not a member of a workspace owned by the caller.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MEMBER_NOT_FOUND
  - 413: The request body is larger than this endpoint accepts.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: PAYLOAD_TOO_LARGE
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/workspaces/members/code

- **Operation ID:** getWorkspacesMembersCode
- **Summary:** Generate an invite code for the authenticated user
- **Auth scope:** workspaces:manage
- **Parameters:** none
- **Request body:** none
- **Success responses:**
  - 200: Invite code generated.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: Persisting the code in cache failed.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

### GET /v2/workspaces/{workspaceId}

- **Operation ID:** getWorkspaceByWorkspaceId
- **Summary:** Get a single workspace
- **Auth scope:** workspaces:manage
- **Parameters:** workspaceId (path, required): string
- **Request body:** none
- **Success responses:**
  - 200: Workspace details.. application/json: object; fields *status, *response; type object
- **Error responses:**
  - 401: The Authorization header is missing, malformed, or the credentials are not valid.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: ACCESS_DENIED
  - 403: `MISSING_SCOPE` when the API key lacks this operation's `x-scope`, `RESOURCE_NOT_ALLOWED` when the key is restricted to resources that do not cover this request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: MISSING_SCOPE, RESOURCE_NOT_ALLOWED
  - 404: The workspace does not exist or the caller is not a member.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: WORKSPACE_NOT_FOUND
  - 429: `KEEP_CALM` when the caller hit this endpoint's own cooldown, `RATE_LIMITED` when it exceeded the global request budget.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: KEEP_CALM, RATE_LIMITED
  - 500: An unexpected error occurred while processing the request.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: INTERNAL_SERVER_ERROR
  - 503: The platform database is temporarily unavailable. Retry in a few seconds.. application/json: #/components/schemas/ErrorBody; fields *status, code, message; example codes: DATABASE_UNAVAILABLE

## Operational interpretation

- Most JSON operations use status plus response on success and status=error, code, message on failure. Some return streams, binary files, 202 processing envelopes, or S3/XML content; follow the route-specific schema above.
- A 202 snapshot/restore response can mean background work is running. Poll the documented list/restore-state GET; do not repeat the create/restore POST to poll.
- RESTORE_IN_PROGRESS is currently a 409 conflict. Older examples may show a different status; current contract and observed status take precedence.
- 429 budgets are account, key, route, and plan specific. Honor Retry-After where present. Never retry a non-idempotent write without inspecting resulting state.
- SDK coverage reported as 74 functional API operations excludes GET /v2/openapi.json and POST /v2/git/webhook/{webhook}. This inventory counts all 76 OpenAPI operation IDs.
