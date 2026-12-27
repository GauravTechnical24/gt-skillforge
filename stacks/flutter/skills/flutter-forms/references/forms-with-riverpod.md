# Forms with Riverpod, drafts and package choices

Read when: connecting forms to repositories with pending/error state, building typed or dynamic forms, persisting drafts, or choosing a forms package.
Targets: flutter_riverpod 3.x, Dart 3.14. Mutation API is experimental (verify). Package APIs: verify on pub.dev.

## Pattern A: widget-owned fields + notifier-owned submit

Controllers stay in `State`; the notifier owns only the async result. Simple and robust.

```dart
@riverpod
class SignIn extends _$SignIn {
  @override
  FutureOr<void> build() {}                         // idle

  Future<bool> submit(String email, String password) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() => ref.read(authRepoProvider).signIn(email, password));
    return !state.hasError;
  }
}

// widget
final signIn = ref.watch(signInProvider);
ref.listen(signInProvider, (_, s) {
  if (s case AsyncError(:final error)) showFailure(context, error);
});
FilledButton(
  onPressed: signIn.isLoading ? null : () async {
    if (!_form.currentState!.validate()) return;
    final ok = await ref.read(signInProvider.notifier).submit(_email.text.trim(), _password.text);
    if (ok && context.mounted) context.go('/');
  },
  child: signIn.isLoading ? const SizedBox.square(dimension: 20, child: CircularProgressIndicator(strokeWidth: 2)) : Text(l10n.signIn),
);
```
Auto-dispose resets state when the screen leaves. Retry (3.x) applies to provider builds, not to commands you call manually.

## Pattern B: typed form state in a Notifier

Use when fields depend on each other, are shared across steps, or must be restorable.

```dart
@freezed
abstract class ProfileDraft with _$ProfileDraft {
  const ProfileDraft._();
  const factory ProfileDraft({@Default('') String name, @Default('') String bio, DateTime? birthday,
      @Default({}) Map<String, String> serverErrors}) = _ProfileDraft;
  Map<String, String> get errors => {
        if (name.trim().isEmpty) 'name': 'required',
        if (bio.length > 280) 'bio': 'tooLong',
      };
  bool get isValid => errors.isEmpty;
}

@riverpod
class ProfileForm extends _$ProfileForm {
  @override
  ProfileDraft build() => const ProfileDraft();
  void setName(String v) => state = state.copyWith(name: v, serverErrors: {...state.serverErrors}..remove('name'));
  void setBio(String v) => state = state.copyWith(bio: v);
}
```
Widgets show `errors` only after the field is touched (track `touched` set) to avoid early errors. Map error codes to l10n in the UI layer.

## Dirty tracking and discard

Compare draft to the loaded entity (`draft != original`) rather than flags. Guard back with `PopScope(canPop: !dirty, onPopInvokedWithResult: (didPop, _) async { if (!didPop && await confirmDiscard(context) && context.mounted) context.pop(); })`.

## Draft persistence

| Draft length | Store |
|---|---|
| short, non-sensitive | preferences JSON keyed by `userId:formId` |
| long/offline | local DB row with status `draft`, then outbox when submitted |
| sensitive | do not persist, or secure storage with expiry |
Save with debounce (500 ms) on change; delete on success/logout. Restore in notifier `build`.

## Edit existing entity

`build()` returns the entity-derived draft (`ref.watch(noteProvider(id)).requireValue` is wrong during loading: use `AsyncNotifier` and show skeleton). Submit as PATCH of changed fields; handle conflict (409/ETag) by showing "changed elsewhere" with merge/overwrite choice.

## Dynamic / schema-driven forms

Model fields as sealed `FieldSpec` (text, select, date, toggle) with validators list; render with a `switch`; values in `Map<String, Object?>` held by a notifier; validate via spec. Consider form_builder (+ form_builder_validators) or reactive_forms when specs come from a server; both bring their own controllers: verify null-safety/Dart 3.14 support first.

## Package comparison

| Package | Model | Pros | Cons |
|---|---|---|---|
| core `Form` | widget tree | zero deps, a11y native | manual cross-field |
| flutter_form_builder | `FormBuilder` + named fields | many field types, validators | own abstractions, rebuild cost on large forms |
| reactive_forms | `FormGroup`/`FormControl` | cross-field, async validators, testable | different mental model |
| formz | immutable inputs with validation | pairs well with Bloc/Riverpod | no widgets |
Default: core + Pattern A/B. Verify maintenance (publish date, Dart 3.14) before adding.

## Idempotent and offline submit

Creates: generate `clientId` (UUID v4) at draft creation, send as idempotency key/header or field; the repository enqueues to the outbox when offline and exposes `pending` state; form shows "Saved, will sync". Never lose the draft on failure.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Typing lag | every keystroke updates provider that rebuilds whole form | per-field `select`, or controllers + update on blur/debounce |
| Cursor jumps | controller text replaced from state on each build | keep controller authoritative; sync only on external change |
| Draft restored for wrong user | key lacks user id | namespace by user, clear on logout |
| Spinner never ends | `AsyncLoading` set, early return without result | use `AsyncValue.guard`, single exit |
| Success snackbar twice | listener plus awaited result both act | choose one place for side effects |
| Back discards silently | no dirty guard | `PopScope` with confirm |

## Checklist

- [ ] Command state per submit (pending/error), buttons disabled when pending
- [ ] Drafts namespaced by user and cleared on logout/success
- [ ] Dirty guard on back; conflict handling on edit
- [ ] Idempotency key on creates
- [ ] Providers tested with fakes (success, validation error, network error)
