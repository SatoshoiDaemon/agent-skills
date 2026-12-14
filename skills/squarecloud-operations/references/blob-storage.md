# Blob Storage

## Choose the interface

- REST API: https://blob.squarecloud.app/v1. Use the current Blob OpenAPI/API reference for exact request schemas, authentication, and response fields.
- JavaScript SDK: verify the installed @squarecloud/blob release; the current research baseline is 4.3.0.
- S3-compatible gateway: https://s3-blob.squarecloud.app. It is a compatibility gateway for supported object operations, not an unrestricted AWS S3 account.
- Dashboard and CLI cover account usage and operational tasks where documented. Discover CLI syntax with squarecloud blob --help.

Keep the main Square Cloud API key in a backend, secret store, or CI secret. Never expose it in browser JavaScript.

## Uploads and browser safety

For a single REST upload, the current endpoint limit is 100 MB. Larger objects use the chunked API flow (up to 10 GiB) or S3 multipart; current APIs allow 32 open multipart/chunked uploads per account. REST parts and S3 parts have different size ranges, so read the selected interface’s live docs. Official SDKs handle multipart when supported. Inspect open uploads and abort abandoned sessions; do not assume they are cleaned up automatically.

For direct browser uploads, a trusted backend first calls POST /v1/upload-tokens using a scoped blob:write credential. Configure a short token lifetime (default 900 seconds, current range 60–3600), low max_uses (default 1), pinned prefix/visibility/expiry, maximum object size, and allowed extensions supported by the current schema. Without a pinned name the service adds a security hash, preventing replacement of an existing object. Return only the token and upload target to the browser. The browser sends bytes to POST /v1/objects or the chunked upload routes; the token is accepted only for upload operations and cannot list, read, update, or delete objects. Do not send the account API key to the browser. Enforce application authorization before issuing a token and apply your own per-user upload limits.

Test token expiry, reuse, prefix enforcement, maximum size, and failure cleanup with non-sensitive fixtures before release. Tokens are bearer credentials; redact them from URLs, logs, analytics, and error reports.

## Objects, naming, metadata, and visibility

Treat object keys as case-sensitive paths, not filesystem paths. Prefixes are key naming conventions; confirm whether a specific operation interprets a prefix as a filter before deleting or listing. Use generated identifiers and validate user-supplied path segments to prevent accidental overwrite or confusing traversal-like keys.

Set content type and cache control deliberately. Custom metadata is currently available on Pro/Enterprise, limited to 5 keys and 512 bytes; verify the live plan rules. Public visibility and CDN delivery make an object accessible to anyone who knows or discovers its URL. Private objects should be served through authenticated application logic or a short-lived temporary URL. Share links are bearer links: anyone holding one can access the shared object until it expires or is revoked.

Use immutable asset names containing a content hash or release identifier, such as assets/app.<hash>.js. Then long-lived CDN caching is safe. To publish changed bytes, upload under a new name and update the manifest/reference. For mutable keys, shorten cache lifetime and use the documented purge/invalidation capability. Do not rely on browser cache clearing to invalidate edge caches.

## Prefix rules and lifecycle

Account prefix rules apply defaults and safety constraints to future uploads: visibility, expiry, cache-control, max size, allowed extensions, and automatic deletion after a chosen number of days. The current account settings API replaces the entire rules list on PUT, so read the existing list first and preserve rules that should remain. The longest matching prefix wins; a prefix such as invoices/ does not match invoices-old/. Limits also apply to copies and S3 writes. Automatic deletion can apply to existing files under that prefix and starts 24 hours after the rule is saved; inspect active_from before relying on it. Deleted objects cannot be recovered. Under-seven-day expiry/deletion and no-cache behavior are plan-gated. Verify rule count and plan entitlements live.

Temporary download links can last 60 seconds to 24 hours and cannot be revoked individually; deleting/moving/changing the object or revoking the key/session that created them invalidates them. Share links can last 60 seconds to 30 days, may be revoked, and can cap downloads; password protection is plan-gated. Share links to public files redirect to the public CDN URL, so private visibility is required when the protection must enforce expiry/password/download caps.

## S3-compatible gateway

Use the provider's documented endpoint and credentials, not the default AWS endpoint. Buckets are provider-managed/fixed. Verify the supported S3 operations, signing region, path-style behavior, and multipart behavior for the chosen SDK before adoption. The gateway returns NotImplemented for bucket policy, CORS, S3 lifecycle, website, encryption, object lock, versions, logging, notifications, replication, ACL/tag writes, and browser POST form uploads. Configure prefix lifecycle rules through the Blob account settings API instead. Do not infer support because an S3 client exposes an operation.

An S3 gateway download is counted as a Blob download for the account's daily download quota. Test a harmless object first and inspect the resulting response and usage statistics.

## Quotas, limits, and billing

Current Blob behavior includes a daily download limit based on both transferred bytes and download count. The reset is 00:00 UTC. Temporary URL downloads, share-link downloads, and S3 gateway downloads count. Public CDN downloads are excluded according to the December 10, 2026 provider announcement and current typed usage statistics.

Use the account stats endpoint (GET https://blob.squarecloud.app/v1/account/stats) and CLI squarecloud blob stats to inspect current included quota, overage configuration, stored bytes, and download usage. Fields and plan entitlements can change; parse the live typed response rather than hard-coding field names from an old version. Daily download exhaustion can stop or reject downloads even if storage quota remains.

Overage billing is an account setting and is not the same as daily download allowance. Verify current plan, included storage, overage switch, current billing period, and any outstanding invoice before a cost-sensitive upload. Do not assume the legacy quota equals the present plan entitlement. Storage overage may be billed; current docs report no transfer fee, but verify current pricing before relying on it.

## Concurrent changes and lifecycle

Concurrent operations on the same object may return OBJECT_BUSY. This is a concurrency signal, not proof the operation failed. Read the object metadata/state before retrying. Use bounded backoff with jitter for a clearly retryable busy result; serialize writes to a key when deterministic last-writer behavior matters.

Avoid concurrent overwrite/delete/restore for the same key. For release assets, upload to a new immutable key, verify content and metadata, then switch references. For a destructive bulk change, list the exact affected keys, save an inventory, and verify the intended prefix before execution.

## Operational checklist

1. Check Blob API/SDK version and current account usage.
2. Confirm object visibility, prefix, cache control, content type, and overwrite semantics.
3. Confirm storage allowance, daily download budget, and overage settings.
4. Upload a test object; verify read path, metadata, CDN behavior, and usage counters.
5. For browser uploads, prove the token cannot read, list, delete, or upload outside its scope.
6. For replacement, publish immutable assets first and update the referencing application after verification.
7. Record deletion/restore evidence and retain an external copy if Blob is the only source of a critical asset.

## Sources

- [Blob Storage service](https://docs.squarecloud.app/en/services/blob.md)
- [Blob API quickstart and endpoint index](https://docs.squarecloud.app/en/blob-reference/quickstart.md)
- [Blob authentication and scopes](https://docs.squarecloud.app/en/blob-reference/authentication.md)
- [Blob upload token endpoint](https://docs.squarecloud.app/en/blob-reference/endpoint/upload-tokens.md)
- [Blob prefix rules](https://docs.squarecloud.app/en/blob-reference/endpoint/settings-put.md)
- [Blob links and sharing](https://docs.squarecloud.app/en/blob-reference/links-and-sharing.md)
- [Blob S3 gateway](https://docs.squarecloud.app/en/blob-reference/s3-compatibility.md)
- [Blob usage statistics](https://docs.squarecloud.app/en/blob-reference/endpoint/stats.md)
- [Blob SDKs](https://squarecloud.app/pt-br/resources/sdks)
