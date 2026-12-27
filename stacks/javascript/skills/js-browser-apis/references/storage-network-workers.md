# Browser storage, network, workers and platform APIs
Read when: persisting data client-side, using fetch/streams/WebSocket/SSE, offloading work to workers, or adopting platform APIs (clipboard, share, notifications, permissions, BroadcastChannel).
Targets: evergreen browsers; secure contexts (HTTPS) required for many APIs. Mark unverified support per MDN before depending on it.

## Storage choice
| Need | Use | Limits/notes |
|---|---|---|
| Session auth | httpOnly `Secure` `SameSite` cookie (set by server) | JS can't read it: good |
| Small prefs (theme, UI state) | `localStorage` (sync, strings, ~5 MB) | never secrets/tokens; blocks main thread |
| Per-tab temporary | `sessionStorage` | |
| Structured/offline/large data | IndexedDB (use `idb` or Dexie) | async, quota-managed |
| Cached responses/assets | Cache API (service worker) | |
| Files/OPFS | Origin Private File System (`navigator.storage.getDirectory()`) | fast, worker sync handles |
| Cross-tab sync | `BroadcastChannel`, `storage` event | |
Ask for durability only when needed: `navigator.storage.persist()`; check `navigator.storage.estimate()`; handle `QuotaExceededError`. Version your schema and migrate (`indexedDB.open(name, version)` upgrade handler). Treat storage as untrusted input (validate on read; other scripts/XSS can modify it). Wrap `localStorage` in try/catch (disabled/private modes).

## fetch patterns
```js
async function api(path, { method = "GET", body, signal } = {}) {
  const res = await fetch(`/api${path}`, {
    method, signal: signal ?? AbortSignal.timeout(10_000),
    headers: { Accept: "application/json", ...(body && { "Content-Type": "application/json" }) },
    credentials: "same-origin",
    body: body && JSON.stringify(body),
  });
  if (!res.ok) throw Object.assign(new Error(`HTTP ${res.status}`), { status: res.status, body: await res.text().catch(() => "") });
  return res.status === 204 ? null : res.json();
}
```
- `fetch` rejects only on network failure: always check `res.ok`.
- CORS: simple vs preflighted; `credentials: "include"` needs explicit `Access-Control-Allow-Origin` (no `*`) and `Allow-Credentials`.
- Uploads: `FormData` (don't set Content-Type); progress via XHR `upload.onprogress` or streaming request bodies (`duplex: "half"`, verify support).
- Download streams: `res.body.getReader()` or `pipeThrough`; `Response.blob()` for small files.
- `keepalive: true` / `navigator.sendBeacon(url, data)` for analytics on page hide (use `visibilitychange`/`pagehide`, not `unload`).
- Cache-control via headers, not `cache: "no-store"` everywhere. `fetchLater()` is new (verify).

## Realtime
| Need | Use |
|---|---|
| Server -> client events, auto-reconnect, simple | `EventSource` (SSE; HTTP/2; `Last-Event-ID`) |
| Bidirectional low latency | `WebSocket` (heartbeat, backoff reconnect, auth via first message or cookie, close codes) |
| Large/streamed | `fetch` streaming, WebTransport (verify support) |
| Peer media | WebRTC |
Reconnect with exponential backoff + jitter; resume from last event id; stop on `visibilitychange` hidden if costly.

## Workers
| Type | For |
|---|---|
| Dedicated `Worker` | CPU-heavy work (parsing, image processing, search indexing) |
| `SharedWorker` | shared connection across tabs (support varies: verify) |
| Service worker | offline, push, caching, background sync |
| Worklets | audio/paint (niche) |
```js
const worker = new Worker(new URL("./parse.worker.js", import.meta.url), { type: "module" });
worker.postMessage({ buffer }, [buffer]);                     // transfer, don't copy
worker.onmessage = (e) => render(e.data);
worker.onerror = (e) => report(e);
// parse.worker.js
self.onmessage = ({ data }) => { self.postMessage(heavy(data.buffer)); };
```
Use Comlink for RPC ergonomics. `OffscreenCanvas` for canvas in workers; `SharedArrayBuffer` needs cross-origin isolation (COOP/COEP headers). Terminate workers when done.

## Other useful platform APIs
| API | Notes |
|---|---|
| `navigator.clipboard.writeText` | needs user gesture + HTTPS |
| `navigator.share` | mobile share sheet; feature-detect |
| `Intl.*`, `Temporal` | formatting; see language references |
| `URL`, `URLSearchParams` | build/parse URLs, never string concat |
| `crypto.randomUUID()`, `crypto.subtle` | IDs and hashing; not for password storage |
| `IntersectionObserver`, `ResizeObserver` | see DOM reference |
| `Notification`/Push | ask permission after user intent; explain value |
| Permissions: `navigator.permissions.query` | check before prompting |
| `Web Locks` | cross-tab mutual exclusion |
| `structuredClone`, `postMessage` | cloning/messaging |
| `requestIdleCallback`, `scheduler.postTask` | background chunks (Safari support: verify) |
| `Page Visibility`, `Page Lifecycle` | pause work, flush state on `pagehide` |
| `Screen Wake Lock`, `Vibration`, `Web Bluetooth/USB` | Chromium-centric: verify |
Feature-detect (`if ("share" in navigator)`), never user-agent sniff; provide fallback UI.

## Security
CSP (`default-src 'self'`; nonce/hash for inline), CORS minimal, `postMessage` always checks `event.origin` and uses explicit target origin, don't store tokens in `localStorage` (XSS-readable), SRI for third-party scripts, `rel="noopener"`, sandbox iframes, `Permissions-Policy`.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `QuotaExceededError` | storage full/private mode | catch; evict; fall back to memory |
| fetch succeeds on 500 | `res.ok` unchecked | check status |
| CORS error with cookies | wildcard origin | explicit origin + credentials header |
| UI freezes parsing big JSON | main thread | worker + transferables |
| WebSocket drops silently | idle proxies | heartbeat/ping, reconnect |
| Beacon lost on close | `unload` fetch | `sendBeacon`/`keepalive` on `pagehide` |
| Stale service worker | cached `sw.js` | `no-cache` on `sw.js`, update prompt |

## Checklist
- [ ] No secrets in web storage; schema versioned; quota handled
- [ ] Every fetch: timeout, `res.ok`, abort on navigation
- [ ] Heavy work in workers with transferables
- [ ] Features detected with fallbacks; permissions asked in context
