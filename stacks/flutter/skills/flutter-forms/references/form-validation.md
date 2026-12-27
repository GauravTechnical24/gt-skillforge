# Form validation patterns

Read when: writing validators, handling server-side errors, async validation, custom `FormField`s, multi-step forms, form tests.
Targets: Flutter 3.50 (`Form`, `FormField`, `TextFormField.forceErrorText`), intl. Widget imports via `material_ui` (verify) or legacy `flutter/material.dart`.

## Validator library

```dart
typedef Validator = String? Function(String? value);

abstract final class V {
  static Validator required(String msg) => (v) => (v == null || v.trim().isEmpty) ? msg : null;
  static Validator minLength(int n, String msg) => (v) => (v ?? '').length < n ? msg : null;
  static Validator email(String msg) => (v) =>
      RegExp(r'^[^\s@]+@[^\s@]+\.[^\s@]{2,}$').hasMatch((v ?? '').trim()) ? null : msg;   // permissive; server is source of truth
  static Validator all(List<Validator> vs) => (v) {
        for (final f in vs) { final e = f(v); if (e != null) return e; }
        return null;
      };
  static Validator match(TextEditingController other, String msg) => (v) => v == other.text ? null : msg;
}
// usage: validator: V.all([V.required(l10n.required), V.email(l10n.invalidEmail)])
```
Messages come from l10n at call time; do not hard-code strings in validators. Email regex stays permissive (never reject valid addresses); verify by sending a code.

## Cross-field and conditional rules

Use a controller read inside validator (`V.match(_password, ...)`), and re-validate dependents: `_password.addListener(() => _confirmKey.currentState?.validate())` with a `GlobalKey<FormFieldState>` on confirm field. Disable (not hide) fields when optional rules do not apply; hidden fields must not block validation (`enabled: false` skips validators only if you wrap logic yourself, so check `enabled` in the validator).

## Server-side errors (Laravel 422, API field errors)

```dart
class FieldErrors { const FieldErrors(this.byField, this.message);
  final Map<String, List<String>> byField; final String? message;
  String? of(String f) => byField[f]?.first;
  factory FieldErrors.fromLaravel(Map<String, dynamic> j) => FieldErrors(
      {for (final e in (j['errors'] as Map<String, dynamic>? ?? {}).entries) e.key: List<String>.from(e.value as List)},
      j['message'] as String?);
}

// state
FieldErrors? _server;
TextFormField(forceErrorText: _server?.of('email'), onChanged: (_) { if (_server != null) setState(() => _server = null); }, ...)
// on submit
try { await repo.register(...); } on ValidationFailure catch (e) { setState(() => _server = e.fields); _form.currentState!.validate(); }
```
`forceErrorText` (Flutter ≥3.2x) shows an error without running validators; clear it when the user edits. For older SDKs hold `errorText` in `InputDecoration`. Non-field errors go to a banner above the button. Serverpod: define a serializable exception in the protocol with a field map and catch its generated class.

## Async validation (e.g. username availability)

```dart
Timer? _debounce; String? _taken;
void _check(String v) {
  _debounce?.cancel();
  _debounce = Timer(const Duration(milliseconds: 400), () async {
    final free = await repo.usernameAvailable(v);
    if (!mounted || _username.text != v) return;       // stale response guard
    setState(() => _taken = free ? null : l10n.usernameTaken);
  });
}
// dispose: _debounce?.cancel();
```
Do not call the network inside `validator` (runs on every rebuild with autovalidate). Always re-check server-side on submit.

## Custom FormField

```dart
class RatingField extends FormField<int> {
  RatingField({super.key, super.onSaved, super.validator, int initial = 0})
      : super(initialValue: initial, builder: (state) => Column(children: [
          Row(children: [for (var i = 1; i <= 5; i++) IconButton(
              tooltip: '$i', icon: Icon(i <= (state.value ?? 0) ? Icons.star : Icons.star_border),
              onPressed: () => state.didChange(i))]),
          if (state.hasError) Text(state.errorText!, style: TextStyle(color: Theme.of(state.context).colorScheme.error)),
        ]));
}
```
Use `didChange`, `FormFieldState.validate()`, `reset()` for consistency with `Form.reset()` / `Form.save()`.

## Multi-step forms

- Draft state in a provider (`DraftNotifier`) keyed to the flow; each step has its own `GlobalKey<FormState>`; "Next" validates only the current step.
- Keep steps in a `PageView`/router sub-routes; on back preserve data. Persist the draft (preferences or DB) if the flow is long (see persistence skill).
- Final review step shows a summary; submit sends one request; show per-step errors if the server rejects a field from an earlier step (navigate to that step).

## Submit pipeline

1. `validate()`; on failure focus first invalid field (`FocusScope` / `Scrollable.ensureVisible` on its context; Flutter focuses the first invalid field automatically in some cases: verify).
2. Set pending, disable inputs/button.
3. Call repository; map failures: validation → fields, auth → banner, network → retry snackbar keeping input.
4. Success: clear sensitive fields (`_password.clear()`), navigate.
Idempotency: send a client-generated idempotency key for POST creates so retries do not duplicate.

## Testing

```dart
testWidgets('shows required error then submits', (t) async {
  await pumpApp(t, const SignInForm(), overrides: [authRepoProvider.overrideWithValue(fake)]);
  await t.tap(find.text('Sign in'));
  await t.pump();
  expect(find.text('Email is required'), findsOneWidget);
  await t.enterText(find.bySemanticsLabel('Email'), 'a@b.co');
  await t.enterText(find.bySemanticsLabel('Password'), 'secret123');
  await t.tap(find.text('Sign in'));
  await t.pumpAndSettle();
  expect(fake.signedIn, isTrue);
});
```
Unit-test validators (empty, whitespace, boundary lengths, unicode). Test server-error mapping and double-tap protection (tap twice, expect one call).

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Errors on first open | `AutovalidateMode.always` | `onUserInteraction` |
| `validate()` returns true but field empty | optional field, no validator | add `required` where needed |
| Form state lost on rotate/resize | controllers in widget rebuilt by parent key change | keep stable `State`, stable keys |
| Error persists after fix (server) | `forceErrorText` not cleared | clear in `onChanged` |
| `currentState` null | `Form` key not attached (key on wrong widget, form in different subtree/Builder) | key on `Form` |
| Keyboard covers submit | non-scrollable body | `SingleChildScrollView`/`ListView` + insets |
| Memory leak | controllers not disposed | dispose |

## Checklist

- [ ] Validators pure, localized, unit-tested
- [ ] Server errors mapped to fields, cleared on edit
- [ ] Submit disabled while pending; idempotency key for creates
- [ ] Sensitive fields cleared; no values in logs
- [ ] Widget tests: invalid, valid, server error, double tap
