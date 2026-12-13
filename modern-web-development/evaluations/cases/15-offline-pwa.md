# Case 15: Offline-capable route

## User request
Make the main route and its last-viewed content available offline after the user has visited once. Explain what is and is not synchronized.

## Observable acceptance
- A repeat visit can render the intended route without network after assets are cached.
- Offline state and unavailable uncached data are clear; no false success is shown for queued mutations.
- Cache versioning and worker update behavior do not mix incompatible HTML and assets.
- Storage/quota clearing and failed installation have a recovery path.
- Any background sync capability is optional; foreground retry works.

## Validation
Test first load, repeat visit, offline navigation, update waiting/activation, cache clearing, and recovery. Use a real service-worker-capable browser context. Do not assume one browser's install prompt behavior generalizes to other OSes.

