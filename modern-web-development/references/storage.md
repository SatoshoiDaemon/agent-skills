# Browser storage and persistence

Choose storage by data lifetime, query shape, transaction needs, size, and sensitivity. All browser storage is origin-scoped and subject to user controls, privacy modes, quota, and eviction.

## Options

- URL/query: shareable navigation state that should survive reload.
- Memory: transient state; fastest and simplest.
- sessionStorage/localStorage: small synchronous string key/value data. Avoid large payloads and hot-path access; localStorage blocks the main thread. Do not put secrets or sensitive personal data there.
- IndexedDB: structured records, indexes, transactions, blobs, and larger datasets. Handle version upgrades, blocked connections, transaction abort, schema migration, and concurrent tabs.
- Cache API: request/response entries, often used by Service Workers. It is not a transparent replacement for HTTP caching; version and evict deliberately.
- Storage API: query estimated usage/quota and request persistent storage where appropriate. A persistence grant is not a backup guarantee.
- Origin Private File System: file-like private storage for supported workflows; feature-detect and handle quota and partial availability.

## Reliability and privacy

Storage can be cleared or evicted. Persist only state needed to restore user work; make writes recoverable and versioned. Do not assume private browsing or WebView storage behaves like desktop storage. Test quota exhaustion and interrupted writes.

Treat stored data as untrusted input: validate schema and version on read. Minimize personal data, define expiry/deletion behavior, and consider account logout/shared-device cleanup. Same-origin scripts can generally access origin storage; XSS can expose it. Do not use local storage as a secret vault.

## Offline and synchronization

Queue offline mutations only when the product can explain pending state and reconcile conflicts. Use stable operation IDs, server acknowledgements, ordering/version data, and idempotency. Define merge, conflict, deletion, and retry policies before sync. Avoid last-write-wins when it can silently erase important user work. Keep local read/write behavior usable when sync is delayed and surface unresolved conflicts.

