# Flutter desktop: windows, menus, input, platform specifics

Read when: building or adapting a Flutter app for Windows, macOS or Linux: window control, menus, shortcuts, drag and drop, files, tray, multi-window, or per-OS quirks.
Targets: Flutter 3.50 (Impeller default on desktop since 3.47, macOS min 12; Windows/Linux flavor guides added in 3.50). Packages to verify on pub.dev: `window_manager`, `tray_manager`, `hotkey_manager`, `desktop_drop`, `file_selector`, `url_launcher`, `path_provider`, `launch_at_startup`. Source: docs.flutter.dev/platform-integration/desktop.

## Setup and prerequisites

| OS | Needs |
|---|---|
| Windows | Windows 10+, Visual Studio with "Desktop development with C++" |
| macOS | Xcode, CocoaPods or SwiftPM; min macOS 12 |
| Linux | `clang cmake ninja-build pkg-config libgtk-3-dev liblzma-dev` |
`flutter create --platforms=windows,macos,linux .` adds folders to an existing project. Run: `flutter run -d windows|macos|linux`. Check `flutter doctor -v`.

## Window management

```dart
await windowManager.ensureInitialized();                 // package:window_manager (verify API)
const opts = WindowOptions(size: Size(1100, 760), minimumSize: Size(720, 520), center: true, titleBarStyle: TitleBarStyle.normal);
await windowManager.waitUntilReadyToShow(opts, () async { await windowManager.show(); await windowManager.focus(); });
```
Persist size/position/maximised state (prefs) and restore on a connected display only. Set native min size in runner code if you avoid plugins (`win32_window.cpp`, `MainFlutterWindow.swift`, GTK `my_application.cc`). Multi-window: Flutter's multi-window support is evolving (verify status in 3.50 docs) or `desktop_multi_window`; state sharing across engines needs IPC.

## Layout and adaptivity

Use window size classes, not platform checks: `LayoutBuilder`/`MediaQuery.sizeOf`. Desktop patterns: navigation rail/sidebar, master-detail panes, resizable splitters, dense mode (`VisualDensity.compact`), hover states, tooltips, right-click context menus (`ContextMenuRegion`/`SelectionArea`), tables with sticky headers, scrollbars always visible (`Scrollbar(thumbVisibility: true)`), mouse wheel and trackpad `ScrollBehavior` with `PointerDeviceKind.mouse` drag where desired.

## Menus, shortcuts, focus

```dart
PlatformMenuBar(menus: [
  PlatformMenu(label: 'File', menus: [
    PlatformMenuItem(label: 'New', shortcut: const SingleActivator(LogicalKeyboardKey.keyN, meta: true), onSelected: newDoc),
  ]),
], child: const AppBody());
```
`meta` for Cmd on macOS, `control` on Windows/Linux: pick via `defaultTargetPlatform` (helper `kIsMac`). Wrap screens in `Shortcuts` + `Actions` (intents) rather than raw `RawKeyboardListener`; `CallbackShortcuts` for simple cases; `FocusTraversalGroup` and `Focus` for keyboard navigation; show shortcuts in tooltips and menus. Windows/Linux in-window menu bars: `MenuBar` widget; macOS: `PlatformMenuBar` (system menu).

## Files, drag-drop, clipboard, tray

| Task | Approach |
|---|---|
| Open/save dialogs | `file_selector` (official, federated) |
| Drag & drop in | `desktop_drop` |
| Paths | `path_provider` (`getApplicationSupportDirectory`), `path` package; no hard-coded separators |
| Clipboard rich data | `super_clipboard` (verify) |
| Tray/menu bar icon | `tray_manager`; macOS menu-bar apps need `LSUIElement` |
| Launch at login | `launch_at_startup` |
| Deep links / protocol | Windows registry/MSIX `protocol`, macOS `CFBundleURLTypes`, Linux `.desktop` MimeType; `app_links` package (verify) |
| Notifications | `local_notifier`/`flutter_local_notifications` (desktop support varies: verify) |
| Single instance | Windows mutex / `window_manager`+IPC, macOS default; Linux D-Bus |

## OS specifics

| OS | Notes |
|---|---|
| macOS | App Sandbox entitlements in `macos/Runner/*.entitlements`: network client, file access (`user-selected.read-write`), camera/mic usage strings; hardened runtime for notarization; `Info.plist` usage strings; Retina; traffic lights/title bar customisation via `window_manager` |
| Windows | high-DPI aware by default; custom title bar needs hit-test regions; `Win32` APIs via `package:win32`/FFI; installer registry entries; Defender SmartScreen reputation requires signing |
| Linux | GTK3; Wayland vs X11 differences (window position APIs limited on Wayland); Snap/Flatpak sandbox permissions; fonts/theme vary |

## Performance and quality

Impeller is default on desktop (verify per-OS fallback flags in docs). Large tables: virtualise, avoid rebuilding whole table on hover. Avoid animations that run while the window is occluded (`TickerMode`, `AppLifecycleListener`). Test: resize extremes, 125/150/200 % scaling, dark/light, multi-monitor, keyboard-only, screen readers (Narrator, VoiceOver, Orca).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Network works in debug, fails in release on macOS | missing sandbox entitlement | add `network.client` to Release entitlements |
| App not focusing/keys ignored | no `Focus` ownership | `autofocus`, `FocusScope` |
| Cmd shortcuts don't fire | used `control` | per-platform `SingleActivator` |
| Window flickers white at start | show before first frame | `waitUntilReadyToShow`, native background color |
| Linux build fails: missing GTK | packages | install dev libs |
| Plugin lacks desktop support | mobile-only plugin | check pub.dev platforms; federated alternative or FFI |
| Blurry on Windows scaling | DPI settings in manifest | keep Flutter runner's manifest defaults |

## Checklist

- [ ] Min window size, persisted geometry, high-DPI verified
- [ ] Menus + shortcuts + focus traversal complete; per-OS modifier keys
- [ ] Sandbox entitlements and permissions correct in Release configs
- [ ] Each plugin's desktop support verified
