# Flutter web: build, Wasm, hosting, PWA, interop

Read when: building or deploying a Flutter web app, choosing CanvasKit vs Wasm, fixing blank pages/CORS/caching, JS interop, or tuning first load.
Targets: Flutter 3.50 (Wasm guidance expanded, `--web-content-hash`, `--no-deprecated-js-interop`), `package:web`, `dart:js_interop`. Sources: docs.flutter.dev/platform-integration/web (verify flag names with `flutter build web --help`).

## Renderers and build modes

| Mode | Command | Notes |
|---|---|---|
| CanvasKit (JS) | `flutter build web --release` | default; widest browser support; ~1.5-2 MB engine download |
| Wasm (skwasm) | `flutter build web --release --wasm` | faster startup/runtime; needs WasmGC browsers (Chrome/Edge 119+, Firefox 120+, Safari recent: check docs for the current compatibility table); falls back to CanvasKit automatically when the browser lacks support (verify behaviour) |
| Multi-threaded Wasm rendering | requires cross-origin isolation headers: `Cross-Origin-Opener-Policy: same-origin`, `Cross-Origin-Embedder-Policy: credentialless` or `require-corp` | otherwise single-threaded (verify) |
| Cache busting | `--web-content-hash` | hashed asset names (3.50) |
| Sub-path hosting | `--base-href /app/` | must start and end with `/` |
| Source maps | `--source-maps` | upload to Sentry; do not expose publicly if sensitive |
| Dart→JS size | `--dart2js-optimization O4` (default in release) | |
HTML renderer is removed. Test the Wasm and JS builds in CI (both).

## Hosting

| Concern | Setting |
|---|---|
| SPA routing | rewrite all non-file paths to `/index.html` (Firebase Hosting `rewrites`, nginx `try_files $uri /index.html`, Netlify `_redirects`: `/* /index.html 200`) |
| Caching | hashed assets: `Cache-Control: public, max-age=31536000, immutable`; `index.html`, `flutter_bootstrap.js`, `flutter_service_worker.js`, `version.json`, `manifest.json`: `no-cache` |
| Compression | brotli/gzip for `.js`, `.wasm`, `.json`; pre-compress and serve with `Content-Encoding` |
| MIME | `.wasm` → `application/wasm`; `.mjs`/`.js` → `text/javascript` |
| Security headers | CSP (allow `wasm-unsafe-eval` for Wasm, `connect-src` to APIs), `X-Content-Type-Options`, `Referrer-Policy`, HSTS; COOP/COEP for threaded Wasm |
| CDN | `--pwa-strategy` and engine from CDN: configure `canvasKitBaseUrl`/`engineRevision` carefully (verify), default self-hosted is safest |
| CORS | server must allow your origin, `Access-Control-Allow-Headers` for custom headers, preflight caching |
URL strategy:
```dart
import 'package:flutter_web_plugins/url_strategy.dart';
void main() { usePathUrlStrategy(); runApp(const App()); }
```
(Not needed on non-web: guard with conditional import or call is a no-op on other platforms via the package; verify.)

## Bootstrap and first load

`web/index.html` uses `{{flutter_bootstrap_js}}` (generated `flutter_bootstrap.js`). Custom loader config: pass `configuration` for renderer, service worker, `onEntrypointLoaded`. Add an HTML/CSS splash in `index.html` visible before Flutter paints; remove on `flutter-first-frame` event. Defer heavy features with `deferred` imports (deferred loading works on web). Compress images, subset fonts (CJK fonts are large: use `--no-web-resources-cdn`? verify; prefer bundled subset), avoid loading Google Fonts at runtime in prod (self-host).

## PWA

`web/manifest.json` (name, icons incl. maskable 192/512, `display: standalone`, theme color). Flutter's service worker was deprecated/removed in recent releases in favour of simple caching (verify current `--pwa-strategy` status in the docs); if you need offline, use a custom service worker (Workbox) and test updates carefully: stale app shells are the main web bug source. Provide an in-app "update available" banner by polling `version.json`.

## Interop

```dart
import 'dart:js_interop';
import 'package:web/web.dart' as web;

@JS('navigator.clipboard.writeText') external JSPromise _write(JSString s);
Future<void> copy(String s) => _write(s.toJS).toDart;
void setTitle(String t) => web.document.title = t;
final lang = web.window.navigator.language;
```
Use `package:web`, `dart:js_interop`, `dart:js_interop_unsafe` rarely. Old `dart:html`, `dart:js`, `package:js` are deprecated; 3.50 adds `--no-deprecated-js-interop` to prove you are clean. Embed existing HTML: `HtmlElementView` with `ui_web.platformViewRegistry.registerViewFactory`. Embed Flutter in a page: multi-view mode (`flutter.js` `addView`, verify) or an iframe.

## Platform differences

| Feature | Web behaviour |
|---|---|
| Files | `file_picker`/`<input type=file>`, no filesystem paths; downloads via `Blob`+anchor |
| Storage | `shared_preferences` → localStorage; IndexedDB via `drift` (wasm sqlite3, needs `sqlite3.wasm` + worker files: follow drift web setup) |
| Networking | `package:http` uses `fetch`/XHR: CORS and cookies rules; no `HttpClient` |
| Auth | prefer redirect/popup flows via `flutter_web_auth_2`; secure cookies HttpOnly from backend; `flutter_secure_storage` on web is not secure (localStorage with WebCrypto) |
| Isolates | not supported: use chunking or Web Workers (Dart compiled worker) |
| Text input/IME/selection | use `SelectionArea`; autofill hints; right-click context menu config (`BrowserContextMenu.disableContextMenu()` when needed) |
| Scrolling | respect browser conventions; `ScrollBehavior` with mouse drag enabled explicitly |
| Fonts | bundled; set `fontFamilyFallback` for emoji/CJK |
| SEO/Meta | static `<title>`, meta tags in `index.html`; dynamic titles via `Title` widget/`SystemChrome.setApplicationSwitcherDescription` (verify) |
| Accessibility | semantics tree is opt-in until a screen reader/hidden button triggers it; test with NVDA/VoiceOver |
| `dart:io` Platform | throws on web: use `defaultTargetPlatform`/`kIsWeb` |

## Testing and CI

`flutter test --platform chrome` for web-only code; `flutter drive -d chrome` / `integration_test` with `chromedriver` (verify); Playwright against `build/web` served locally for e2e including headers. CI: `flutter build web --release --wasm --web-content-hash` then deploy artifacts; run Lighthouse for performance budgets; upload source maps to the crash tool.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Blank page, console 404 for `main.dart.js` | wrong `--base-href` | match hosting path |
| Old version after deploy | cached `index.html`/service worker | `no-cache`, content hash, update banner |
| `Failed to load wasm` / MIME error | `.wasm` MIME or CSP | set type, add `wasm-unsafe-eval` |
| CORS error on API | server config | allow origin/headers; do not proxy through the CDN blindly |
| Refresh on deep link gives 404 | no SPA fallback | rewrite rule |
| Slow first paint | large CanvasKit/fonts | Wasm, subset fonts, splash, defer |
| `Unsupported operation: Platform._operatingSystem` | `dart:io` Platform on web | `defaultTargetPlatform` |
| Text not selectable | no `SelectionArea` | wrap pages |

## Checklist

- [ ] JS and Wasm builds tested; fallback verified
- [ ] SPA rewrites, cache headers, MIME, compression, security headers set
- [ ] `dart:io`/`dart:html` absent from shared code
- [ ] Update flow tested (stale cache scenario); source maps uploaded privately
