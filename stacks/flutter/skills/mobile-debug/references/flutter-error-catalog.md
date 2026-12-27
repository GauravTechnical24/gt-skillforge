# Flutter runtime error catalog

Read when: a Flutter exception, red screen, layout error or console warning needs a root-cause fix.
Targets: Flutter 3.50. Messages paraphrased from the framework (grep your log for the quoted fragment).

## Layout errors

| Message fragment | Cause | Fix |
|---|---|---|
| `A RenderFlex overflowed by N pixels` | children wider/taller than parent | `Expanded`/`Flexible`, `Wrap`, scrollable, `FittedBox`, `maxLines`+ellipsis; test with 200 % text |
| `Vertical viewport was given unbounded height` | `ListView` inside `Column` | wrap in `Expanded`, or `shrinkWrap` for tiny lists, or slivers |
| `BoxConstraints forces an infinite width` | `Row` child/`TextField` in unbounded horizontal | `Expanded`/`SizedBox(width:)` |
| `RenderBox was not laid out` | follow-on of an earlier error | fix the first error only |
| `Incorrect use of ParentDataWidget` | `Expanded` not under Flex, `Positioned` not under Stack | move widget |
| `Cannot hit test a render box with no size` | zero-size widget receiving taps | give size/constraints |
Debug: DevTools Inspector → Layout Explorer; `debugPaintSizeEnabled = true`; `flutter run` prints the widget creation chain (the "relevant error-causing widget" line points to your file).

## Lifecycle and context

| Message | Cause | Fix |
|---|---|---|
| `setState() called after dispose()` | async finished after unmount | `if (!mounted) return;`, cancel work |
| `Looking up a deactivated widget's ancestor is unsafe` | `context` after await/pop | `context.mounted`; capture `Navigator.of(context)`/`ScaffoldMessenger` before await |
| `setState() or markNeedsBuild() called during build` | state change inside `build` / provider modified in build | schedule in `addPostFrameCallback`/`Future.microtask`, or move to notifier init |
| `Navigator operation requested with a context that does not include a Navigator` | context above `MaterialApp` | use `Builder` or router/navigatorKey |
| `No MediaQuery/Theme/Overlay widget found` | context above the widget that provides it | `Builder`, move provider up |
| `Bad state: No element` | `first`/`single` on empty | `firstOrNull` / guard |
| `Cannot use "ref" after the widget was disposed` / `ref.mounted` false | Riverpod async after dispose | check `ref.mounted`, cancel via `onDispose` |
| `A <Controller> was used after being disposed` | disposed controller still referenced | dispose once, null the field, no use in callbacks after dispose |
| `Duplicate GlobalKey detected` | same key in two places | unique keys/`ValueKey` |
| `Each child must be laid out exactly once` / `Multiple widgets used the same GlobalKey` | key reuse across rebuilds | stable unique keys |
| `The same RenderObject was mounted twice` | reuse of the same widget instance with GlobalKey | create new instances |
| `Zone mismatch` | `ensureInitialized` and `runApp` in different zones | same zone |

## Platform and plugin

| Symptom | Cause | Fix |
|---|---|---|
| `MissingPluginException(No implementation found for method X)` | plugin added while app running, wrong platform, or unit test | full restart/rebuild; check the plugin supports platform; mock channel in tests |
| `PlatformException(channel-error...)` Pigeon | native side not registered / hot restart | rebuild; ensure `setUp` called in `configureFlutterEngine` |
| `Unhandled Exception: PlatformException(...)` from plugin | missing permission/entitlement | manifest/Info.plist, then request |
| App crash only in release | R8 removed class, tree-shaken, obfuscation + reflection | keep rules; `--no-obfuscate` to bisect; check `@pragma('vm:entry-point')` |
| `Null check operator used on a null value` | `!` on null | find invariant; model nullable explicitly |
| `type 'Null' is not a subtype of type 'String'` | API field missing | nullable field/default in model; log payload keys, not values |
| `type '_Map<String,dynamic>' is not a subtype of 'Map<String,Object?>'` (older) | cast of JSON | `Map<String, Object?>.from(x as Map)` |
| `FormatException: Unexpected character` | HTML/empty body parsed as JSON | check status/content-type first |
| `HandshakeException`/`CERTIFICATE_VERIFY_FAILED` | wrong time, proxy CA, pinned cert rotated, emulator without CA | fix cause, never disable validation |
| `SocketException: Failed host lookup` | offline/DNS/emulator network | handle as `OfflineFailure`; check INTERNET permission (release manifest) |
| `Connection refused` on Android emulator | `localhost` is the emulator | `10.0.2.2` |
| iOS `NSLocalNetworkUsageDescription`/ATS blocking | plain HTTP/local net | HTTPS; usage string |

## Asset, font, build-time

| Symptom | Fix |
|---|---|
| `Unable to load asset` | declare in `pubspec.yaml` (directory entries end `/`, not recursive), `flutter pub get`, restart; path is case-sensitive |
| Icons show as boxes | font not included (`uses-material-design: true`), or tree-shaking dynamic `IconData` (`--no-tree-shake-icons` only if you build IconData from codepoints) |
| `Error: Member not found` after upgrade | package not updated for new SDK | `flutter pub upgrade <pkg>` |
| `Version solving failed` | conflicting constraints | `flutter pub deps`, `dart pub outdated`, bump the blocking package, avoid `dependency_overrides` in app releases |

## Debug flags and helpers

```dart
debugPrintRebuildDirtyWidgets = true;    // who rebuilds
debugRepaintRainbowEnabled = true;       // repaint
debugPrintGestureArenaDiagnostics = true;
debugDumpApp(); debugDumpRenderTree(); debugDumpSemanticsTree();
```
`flutter run -v`, `flutter logs`, `flutter doctor -v`, `flutter analyze`. In DevTools use "Inspect widget selection mode" to jump from UI to source.

## Pitfalls in debugging itself

| Symptom | Cause | Fix |
|---|---|---|
| Bug disappears after hot reload | init code not re-run | hot restart / full rebuild |
| Works in debug, fails release | AOT, tree shaking, R8, flavors, missing permission in main manifest (debug manifest adds INTERNET) | reproduce with `--release`/`--profile` |
| Error text truncated | console line limit | `flutter logs` or `debugPrint` with `wrapWidth` |
| Fixing last error | cascades | start at the first |

## Checklist

- [ ] First error identified; widget chain read
- [ ] Reproduced in the failing mode (release/profile)
- [ ] Regression test added
