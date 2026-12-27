# Biometrics, app lock, verification/reset and account deletion

Read when: adding biometric unlock or app lock, step-up authentication, email verification/password reset flows, or account deletion and store compliance.
Targets: `local_auth` (verify the current major: its API options changed over time), Flutter 3.50, iOS 27, Android 17. Policies: Apple App Store Review Guidelines 5.1.1(v), Google Play account deletion requirements (verify current text).

## Biometric unlock

```dart
final auth = LocalAuthentication();
Future<bool> unlock(String reason) async {
  if (!await auth.isDeviceSupported() || !await auth.canCheckBiometrics) return false;
  try {
    return await auth.authenticate(localizedReason: reason, biometricOnly: false);   // allow device credential fallback; param names vary by version (verify)
  } on LocalAuthException catch (e) {                                                  // exception type varies by version (verify)
    log.info('biometric failed: ${e.code}');
    return false;
  }
}
```
Platform setup: Android `USE_BIOMETRIC` permission, `FlutterFragmentActivity` as the main activity base (required by the plugin: verify); iOS `NSFaceIDUsageDescription` in Info.plist (localized).

## What biometrics can and cannot do

| Use | OK? |
|---|---|
| Gate access to locally stored session/token (app lock) | yes |
| Release a key stored with biometric access control (Keystore/Keychain) to sign a server challenge | yes, strongest (verify plugin support) |
| Replace server authentication by "biometric passed" boolean | no: client-side boolean is forgeable on rooted/jailbroken devices |
| Step-up for sensitive actions | yes, plus server-side step-up token |
Treat the plugin result as a UI gate for local data; for server trust, bind the credential to a key pair or a passkey.

## App lock

```dart
@Riverpod(keepAlive: true)
class AppLock extends _$AppLock {
  @override LockState build() => ref.watch(settingsProvider).appLockEnabled ? LockState.locked : LockState.unlocked;
  Future<void> tryUnlock() async { if (await ref.read(biometricGateProvider).unlock('Unlock')) state = LockState.unlocked; }
  void lock() { if (ref.read(settingsProvider).appLockEnabled) state = LockState.locked; }
}
// lifecycle: lock after 30-60 s in background
AppLifecycleListener(onHide: _hiddenAt = DateTime.now, onShow: () { if (elapsed > grace) lock(); })
```
Overlay a lock screen above the navigator (builder in `MaterialApp.router(builder:)`), blank the app switcher snapshot: Android `FLAG_SECURE` (via plugin/channel) for sensitive screens; iOS blur on `inactive` (a flag in the root widget replacing content). Provide device-credential fallback and "log out" on the lock screen. Limit attempts is OS-managed.

## Step-up (re-authentication)

For actions like change email/password, export data, payments: require recent auth. Client: prompt password/biometric → backend issues short-lived `step_up` token (≤5 min) → send with the sensitive request; backend enforces `auth_time` freshness. Laravel: `password.confirm` middleware pattern (`/user/confirm-password`, remembers confirmation for N seconds); Serverpod: custom scope/endpoint check (verify).

## Email verification and password reset

| Flow | Steps |
|---|---|
| Verify email | signup → `Authenticated(emailVerified: false)` → gate features, banner "Verify email" with resend (cooldown) → link (App Link `/auth/verify?...`) → app calls API → refresh user |
| Forgot password | request (always generic success) → emailed link/code → `/auth/reset?token=...` screen → new password form (min length 8–12, allow long, check against breached list server-side) → revoke all sessions → sign in |
| Change password | step-up → new password → server revokes other sessions |
| Change email | confirm via both addresses or step-up; do not switch until verified |
Links open in-app only when verified App Links; otherwise web page with "Open app". Tokens single-use; show "link expired" with request-new action; never reveal whether an email exists.

## Account deletion (required by stores)

Requirements: if the app supports account creation, it must allow initiating deletion **in-app** (and Play also requires a web link in the Data safety form). Implement:
1. Settings → Delete account (visible, not buried); explain what is deleted/retained (legal retention).
2. Re-authenticate (step-up). Offer data export first when relevant.
3. `DELETE /me` (or soft-delete request with grace period, stated clearly); backend removes/anonymizes data, revokes sessions, revokes provider tokens (Apple Sign in revoke) and cancels subscriptions or instructs how.
4. Client: run the session cleaner, show confirmation, navigate to welcome. Handle failure (retry, contact support) without leaving half-deleted state.
5. Active subscriptions via store billing are not cancelled by deletion: tell users to cancel in store settings.
Test end-to-end with a throwaway account, including social-provider accounts.

## Privacy and consent hooks

Collect consent before analytics/crash SDK init when law requires (GDPR/ePrivacy): gate SDK initialization on stored consent; provide withdraw option; Apple privacy manifest and ATT only if tracking (verify requirements with the release skill). Data export/delete endpoints for DSAR.

## Testing

| Case | Check |
|---|---|
| Biometric unavailable/not enrolled/cancelled/locked out | graceful fallback, no crash |
| Lock after background grace | locks; unlock restores same route/state |
| Reset link expired/reused | error screen, can request again |
| Deletion success/failure/offline | state consistent, retry works |
| Social account delete | provider token revoked (server log) |
Use a fake `BiometricGate`; platform dialogs verified manually per OS version.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `local_auth` fails on Android with fragment error | activity not `FlutterFragmentActivity` | change `MainActivity` base |
| Face ID prompt crashes | missing usage description | add `NSFaceIDUsageDescription` |
| Lock screen shows stale screenshot | no snapshot protection | blur/secure flag |
| Reset link opens website | App Link unverified | fix association files |
| Review rejection (deletion) | only "deactivate" or web-only deletion | in-app deletion flow |
| Users locked out after biometric change | key invalidated | fallback to password re-login |

## Checklist

- [ ] Biometric/app lock only gates local access; server trust via keys/step-up
- [ ] Fallback path (device credential/password) always available
- [ ] Reset/verify flows safe against enumeration and token reuse
- [ ] In-app account deletion tested incl. provider revocation
- [ ] Consent gating before analytics/crash SDKs where required
