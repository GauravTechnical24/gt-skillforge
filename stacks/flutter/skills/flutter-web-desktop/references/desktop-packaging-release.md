# Desktop packaging, signing, updates and CI

Read when: shipping Windows/macOS/Linux builds: installers, code signing, notarization, store submission, auto-update, or release CI.
Targets: Flutter 3.50, tools `msix`, Inno Setup/WiX, `create-dmg`, `xcrun notarytool`, Snapcraft/Flatpak/AppImage, `fastforge` (verify names and flags). Sources: docs.flutter.dev/deployment/windows, /macos, /linux.

## Build outputs

| OS | Command | Output |
|---|---|---|
| Windows | `flutter build windows --release` | `build/windows/x64/runner/Release/` (exe + dlls + data/) |
| macOS | `flutter build macos --release` | `build/macos/Build/Products/Release/<App>.app` |
| Linux | `flutter build linux --release` | `build/linux/x64/release/bundle/` |
Pass `--dart-define-from-file`, `--obfuscate --split-debug-info=...`, `--build-name`, `--build-number` as on mobile. Flavors: see the flavor guides added to docs in 3.50 (verify).

## Windows

| Route | Steps |
|---|---|
| MSIX (Store/enterprise/sideload) | `dart run msix:create` with pubspec `msix_config` (display name, publisher, identity, logo, capabilities, `protocol_activation`), sign with certificate (`certificate_path`, password from env) or Store identity |
| Classic installer | Inno Setup script (`.iss`) packaging the Release folder + VC++ redistributable check; or WiX/MSI for enterprise |
| Code signing | EV/OV cert or Azure Trusted Signing/Artifact Signing (verify product name) with `signtool sign /fd SHA256 /tr <timestamp-url> /td SHA256 ...`; always timestamp; sign exe, dlls you ship and installer |
| SmartScreen | reputation builds over time; EV or Store distribution avoids warnings |
Include the Visual C++ runtime (`msvcp140.dll`, `vcruntime140.dll`) next to the exe or install the redistributable.

## macOS

1. Release entitlements: sandbox (`com.apple.security.app-sandbox`), `network.client`, file access as needed.
2. Sign: Xcode archive with Developer ID Application cert (outside the store) or Mac App Store distribution cert/profile.
3. Hardened runtime on; sign nested frameworks inside-out (`codesign --deep` is discouraged; Xcode handles when archiving).
4. Package: `create-dmg` or `hdiutil`, or `.pkg` with `productbuild`.
5. Notarize + staple:
```bash
xcrun notarytool submit MyApp.dmg --key AuthKey.p8 --key-id $KEY_ID --issuer $ISSUER --wait
xcrun stapler staple MyApp.dmg
spctl -a -t open --context context:primary-signature -v MyApp.dmg   # verify Gatekeeper
```
Mac App Store: upload via Xcode/Transporter; same App Store Connect flow as iOS (privacy, screenshots at macOS sizes). Universal binary (arm64 + x86_64) is the default for Flutter releases; verify with `lipo -info`.

## Linux

| Format | Use |
|---|---|
| Snap (`snapcraft.yaml`, `base: core24`, plugin `flutter`) | Snap Store, auto-updates, confinement plugs (network, home) |
| Flatpak | Flathub, sandbox portals |
| AppImage | portable single file; no auto-update unless `zsync` |
| `.deb`/`.rpm` | distro repos; ship `.desktop` file, icons, dependencies (`libgtk-3-0`) |
Bundle must include `lib/` and `data/` folders; set RPATH properly (Flutter's CMake does). Test on Ubuntu LTS (X11 + Wayland) and Fedora.

## Auto-update

| Option | Notes |
|---|---|
| Store channels | MSIX/Microsoft Store, Mac App Store, Snap/Flathub update themselves |
| `auto_updater` package (Sparkle on macOS, WinSparkle on Windows; verify) | appcast XML hosted on HTTPS, EdDSA/DSA signed updates |
| Custom | check version endpoint → download installer → verify signature/hash → launch installer → exit |
Always verify update signatures; serve over HTTPS; support rollback by publishing a higher version; stage rollouts by appcast channels.

## CI (GitHub Actions matrix)

```yaml
strategy: { matrix: { os: [windows-latest, macos-latest, ubuntu-latest] } }
steps:
  - uses: actions/checkout@v4
  - uses: subosito/flutter-action@v2
    with: { flutter-version-file: pubspec.yaml, cache: true }
  - if: runner.os == 'Linux'
    run: sudo apt-get update && sudo apt-get install -y clang cmake ninja-build pkg-config libgtk-3-dev liblzma-dev
  - run: flutter build ${{ runner.os == 'Windows' && 'windows' || runner.os == 'macOS' && 'macos' || 'linux' }} --release
```
Signing secrets as environment secrets; Windows cert from Azure Key Vault/HSM (EV certs often require hardware tokens: use cloud signing); macOS: import cert to a temp keychain, notarize in the job; upload artifacts and symbols; smoke test by launching the app headlessly (`xvfb-run` on Linux).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| "App is damaged" on macOS | unsigned/not notarized/quarantine | sign, notarize, staple |
| Windows "missing VCRUNTIME140.dll" | redistributable absent | bundle/install |
| MSIX install fails | publisher mismatch with cert subject | match `publisher` to certificate subject |
| Notarization rejected | unsigned nested binaries / no hardened runtime | sign all, enable runtime, read log (`notarytool log`) |
| Linux app won't start on other distro | glibc/GTK version | build on oldest supported base; Snap/Flatpak |
| Update loop | version not bumped in artifact | same version source in build and appcast |

## Checklist

- [ ] Signed artifacts on every OS (timestamped), notarized on macOS
- [ ] Entitlements/capabilities match features; Release config tested
- [ ] Auto-update signed and verified, or store-managed
- [ ] CI builds and smoke-tests each OS from a tag
