---
name: flutter-forms
description: Use for Flutter forms and input: Form/TextFormField validation, focus and keyboard handling, autofill, formatters, server-side errors, multi-step forms, double-submit protection and form tests.
---

# Flutter Forms and Input

Targets: Flutter 3.50 core widgets (`Form`, `TextFormField`, `FormField<T>`), Riverpod 3 for submit state. Packages (form_builder, reactive_forms, formz) are optional (verify on pub.dev).

## Quick rules

- Use `Form` + `GlobalKey<FormState>` + `TextFormField` validators for standard screens; add a package only for large dynamic forms.
- `autovalidateMode: AutovalidateMode.onUserInteraction` (never validate pristine fields on first build). Validate fully again on submit.
- Controllers/focus nodes live in `State` (or hooks), created in `initState`, disposed in `dispose`. Never create them in `build`.
- Validators are pure functions returning `String?` (localized message) kept in `features/<f>/domain/validators.dart`; unit-test them.
- Set `keyboardType`, `textInputAction`, `autofillHints`, `textCapitalization`, `autocorrect`/`enableSuggestions` for every field. Email/password/OTP fields must have autofill hints.
- Chain fields with `textInputAction: next` and `onFieldSubmitted: (_) => FocusScope.of(context).nextFocus()`; last field submits.
- Disable the submit button while pending; ignore taps while a submit runs (double-submit guard); show inline progress.
- Map backend validation errors (Laravel 422 `errors{field:[msg]}`, Serverpod typed exceptions) to field `forceErrorText`/`errorText`; keep unmapped ones as a form-level banner.
- Money, quantity: parse to integer minor units/num via `intl` `NumberFormat`; never store as double text.
- Trim input before validating/sending; never trim passwords.
- Preserve form state across rotation/fold/resize: keep values in controllers owned by a long-lived `State` or a provider, not in route-rebuilt widgets.
- Dismiss keyboard on scroll/tap outside: `onTapOutside: (_) => FocusManager.instance.primaryFocus?.unfocus()`; `Scaffold(resizeToAvoidBottomInset: true)` and scrollable body.
- Accessibility: visible labels (not hint-only), error text readable by screen reader, touch targets ≥48dp, `semanticsLabel` for icon-only suffixes.
- Confirm on back when dirty: `PopScope(canPop: !dirty, ...)`.

## Decision table

| Need | Use |
|---|---|
| Login, signup, settings (<10 fields) | plain `Form` + validators |
| Dynamic/large schema-driven forms | form_builder (+validators) or reactive_forms |
| Complex cross-field rules, strong typing | state in a Riverpod `Notifier` with sealed field errors (or formz) |
| Multi-step wizard | one provider holding the draft; each step has its own `Form` |
| Async uniqueness check | debounced validator calling repository; set `forceErrorText` |
| Rich input (date, phone, currency) | `showDatePicker`, `inputFormatters`, locale-aware parsing; phone libs (verify) |

## Minimal pattern

```dart
final _form = GlobalKey<FormState>();
...
Form(key: _form, autovalidateMode: AutovalidateMode.onUserInteraction, child: Column(children: [
  TextFormField(controller: _email, keyboardType: TextInputType.emailAddress,
    autofillHints: const [AutofillHints.email], textInputAction: TextInputAction.next,
    validator: Validators.email(l10n), decoration: InputDecoration(labelText: l10n.email)),
  FilledButton(onPressed: submitting ? null : _submit, child: Text(l10n.signIn)),
]));
Future<void> _submit() async {
  if (!_form.currentState!.validate()) return;
  ...
}
```

## References

| File | Read when |
|---|---|
| `references/form-validation.md` | validators, cross-field rules, server errors, async validation, custom FormField, multi-step, tests |
| `references/input-patterns.md` | keyboard/focus/autofill, formatters, passwords, OTP, dates, currency, search fields, accessibility of inputs |
| `references/forms-with-riverpod.md` | submit state with notifiers/mutations, draft persistence, typed form state, dynamic forms, package choices |
