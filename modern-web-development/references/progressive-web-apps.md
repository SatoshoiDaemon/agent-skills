# Progressive Web Apps and offline behavior

A PWA is a web application with an installable experience where supported, not a separate runtime with uniform guarantees. The browser and OS determine installation UI, background execution, share targets, and storage behavior.

## Manifest and installation

Provide a valid Web App Manifest with a stable application identity, names, icons, start URL, display mode, and scope that match deployment. Link it from the document and serve it over HTTPS. Verify install criteria, icon masks, launch behavior, and update behavior separately on each target browser/OS. Do not assume a browser will show an install prompt or expose the same install API.

## Service Worker lifecycle and caching

A Service Worker is event-driven and can be terminated between events. Install, activate, and controller changes are asynchronous and can overlap older page clients. Use versioned caches and an explicit cleanup policy. Do not force skipWaiting/clients.claim without a migration strategy for old open tabs; mixed HTML and asset versions can break an active session.

Choose a cache strategy per resource:
- Cache-first for immutable, versioned static assets.
- Network-first or stale-while-revalidate for content that can be served stale under a defined policy.
- Network-only for sensitive or highly personalized data unless there is a carefully reviewed local data boundary.

Do not cache authenticated responses or API mutations indiscriminately. Respect HTTP cache, Vary, credentials, and private data rules. Handle quota, opaque cross-origin responses, cache corruption, failed install, and old-cache cleanup.

## Offline and update behavior

Offline support requires usable routes and state, not merely a registered worker. Design an offline fallback, communicate connection/sync state, persist user work safely, and define retry/conflict behavior. Test first install, repeat visit, offline navigation, flaky network, update waiting, update activation, rollback, and storage clearing.

Background Sync, Periodic Background Sync, Push, and other background capabilities vary by browser, platform, permission, and power policy. Treat them as optional enhancements. Provide foreground sync/retry and visible pending state. Never assume periodic execution or silent delivery.

## Recover inconsistent versions

Include a safe recovery path for a page whose worker controls mismatched files: detect failed chunk loads, offer or perform one bounded reload/update, preserve unsaved work, and avoid infinite reload loops. Give users a way to retry when offline. Keep migrations backward-compatible across at least the period in which old tabs can remain open.

