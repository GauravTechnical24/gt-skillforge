---
name: js-browser-apis
description: Use for browser JavaScript: DOM and events, observers, custom elements, fetch, storage, IndexedDB, workers, SSE/WebSocket, clipboard and other platform APIs, XSS-safe rendering.
---

# Browser JavaScript APIs

## Quick rules
- Render with `textContent`, DOM APIs or `<template>`; never `innerHTML` with untrusted data; sanitize (DOMPurify or Sanitizer API, verify support) and consider Trusted Types + CSP.
- One teardown path per component: pass an `AbortController` signal to `addEventListener`; `disconnect()` observers; terminate workers.
- Delegate events for dynamic lists; `{ passive: true }` for scroll/touch/wheel; pointer events over mouse/touch; handle IME with `e.isComposing`.
- Prefer observers (`IntersectionObserver`, `ResizeObserver`) and CSS over scroll/resize polling.
- Batch DOM reads then writes; `requestAnimationFrame` for visual updates; no forced reflow in hot paths.
- `fetch` only rejects on network errors: check `res.ok`; add `AbortSignal.timeout`; use `URL`/`URLSearchParams` to build URLs; `credentials` explicit.
- Storage: tokens/secrets never in `localStorage`; session auth uses httpOnly cookies; IndexedDB (via `idb`/Dexie) for structured data; version schemas; catch `QuotaExceededError`.
- Heavy CPU work goes to a Worker with transferable buffers; main thread tasks stay under 50 ms.
- Realtime: SSE for server push, WebSocket for bidirectional with heartbeat and backoff+jitter reconnect; send analytics on `pagehide` via `sendBeacon`/`keepalive`, never `unload`.
- `postMessage` always checks `event.origin` and sets an explicit target origin.
- Feature-detect (`"share" in navigator`), never sniff user agents; ask permissions after user intent; secure-context APIs need HTTPS.
- Custom elements: hyphenated name, work in `connectedCallback`, clean up in `disconnectedCallback`, theme via CSS custom properties and `::part()`.
- Avoid `unload`/`beforeunload` unless dirty (bfcache); SPA navigation updates title and moves focus.
- Check MDN/Baseline for newer APIs (Navigation API, Sanitizer, `scheduler.yield`, Temporal) and mark support as verify.

## Storage choice
| Data | Use |
|---|---|
| Session | httpOnly cookie |
| Small UI prefs | `localStorage` |
| Large/structured/offline | IndexedDB |
| Files, fast IO | OPFS |
| Cross-tab messages | `BroadcastChannel` |

## References
| File | Read when |
|---|---|
| `references/dom-events-observers.md` | DOM updates, event patterns, observers, layout thrash, custom elements |
| `references/storage-network-workers.md` | storage, fetch/streams, SSE/WebSocket, workers, platform APIs, browser security |
