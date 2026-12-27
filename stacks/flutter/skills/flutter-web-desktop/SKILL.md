---
name: flutter-web-desktop
description: Use for Flutter web (Wasm, CanvasKit, PWA, SEO, hosting) and desktop (Windows, macOS, Linux: windowing, menus, shortcuts, packaging, signing, updates).
---

# Flutter web and desktop

Check `flutter config` and `flutter devices` first; confirm which targets the project enables.

## Quick rules

- Never import `dart:io` or `dart:html` in shared code. Use conditional imports/exports (`if (dart.library.js_interop)`), `package:web` + `dart:js_interop` for browser APIs, `kIsWeb` for branching.
- Web build: `flutter build web --release` (CanvasKit) or `--wasm` (skwasm, faster; needs a Wasm-capable browser and correct headers). Serve with correct MIME types, caching, and compression.
- Cache-bust with `--web-content-hash` (Flutter 3.50) or versioned paths; keep `index.html` and `flutter_service_worker.js` non-cacheable (`no-cache`).
- Set `--base-href` for sub-path hosting; use path URL strategy (`usePathUrlStrategy()`) plus an SPA fallback to `index.html`.
- Flutter web is an app, not a document site: for SEO-critical pages use a separate content site or SSR site; flutter web suits dashboards, tools, authenticated apps.
- Accessibility on web: enable semantics (`SemanticsBinding.instance.ensureSemantics()` for screen-reader users when needed), keyboard focus, text selection with `SelectionArea`.
- Web storage and network differ: CORS applies, no raw sockets, no isolates, cookies for auth need `SameSite`/`Secure` and CORS credentials config.
- Desktop: responsive windows with min size, keyboard shortcuts (`Shortcuts`/`Actions`), menu bar (`PlatformMenuBar`), focus traversal, pointer hover, scroll with mouse wheel and trackpad, high-DPI.
- Desktop signing is mandatory for distribution: Windows (Authenticode/MSIX), macOS (Developer ID + notarization, hardened runtime, sandbox entitlements), Linux (Snap/Flatpak/AppImage/deb as needed).
- macOS sandbox: add `com.apple.security.network.client` (and server if listening) in both `DebugProfile.entitlements` and `Release.entitlements`; missing entitlements cause silent network failures in release.
- Use platform-adaptive plugins; verify each plugin's platform support table on pub.dev before adopting.
- Test each target: `flutter test` runs everywhere; integration tests per platform (`-d chrome`, `-d windows|macos|linux`); web e2e with Playwright against the built output.

## Decision table

| Need | Choose |
|---|---|
| Public marketing/SEO site | not Flutter web; static/SSR site |
| Internal tool / dashboard / PWA | Flutter web (Wasm if audience browsers allow) |
| One codebase phone + desktop | adaptive layouts + platform checks |
| Windows distribution | MSIX (Store/enterprise) or Inno Setup/WiX installer + code signing |
| macOS distribution | notarized DMG/PKG outside the store, or Mac App Store (sandbox) |
| Linux distribution | Snap/Flatpak/AppImage; deb/rpm for repos |

## References

| File | Read when |
|---|---|
| `references/web-build-deploy.md` | web build modes, Wasm, hosting headers, PWA, routing, JS interop, web pitfalls |
| `references/desktop-apps.md` | window management, menus, shortcuts, plugins, file access, per-OS specifics |
| `references/desktop-packaging-release.md` | signing, notarization, MSIX/installers, Linux packages, auto-update, CI |
