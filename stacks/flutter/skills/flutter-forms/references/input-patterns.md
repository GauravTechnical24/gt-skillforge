# Input patterns: keyboard, focus, autofill, formatters

Read when: configuring text fields for specific data (email, password, OTP, phone, money, dates, search), fixing keyboard/focus problems, or making inputs accessible.
Targets: Flutter 3.50, intl. Imports via `material_ui` (verify).

## Field recipes

| Field | Config |
|---|---|
| Email | `keyboardType: emailAddress`, `autofillHints: [AutofillHints.email]`, `autocorrect: false`, `enableSuggestions: false`, `textCapitalization: none` |
| Password | `obscureText: _hide`, `autofillHints: [AutofillHints.password]` (login) / `newPassword` (signup), `enableSuggestions: false`, `autocorrect: false`, visibility toggle `IconButton(tooltip:)` |
| One-time code | `keyboardType: number`, `autofillHints: [AutofillHints.oneTimeCode]`, `LengthLimitingTextInputFormatter(6)`, `FilteringTextInputFormatter.digitsOnly` |
| Name | `textCapitalization: words`, `autofillHints: [AutofillHints.name]` |
| Phone | `keyboardType: phone`, `autofillHints: [AutofillHints.telephoneNumber]`, store E.164 (parse with a phone lib, verify) |
| Multiline | `keyboardType: multiline`, `maxLines: null`/`minLines: 3`, `textInputAction: newline` |
| Search | `SearchBar`/`SearchAnchor` or `TextField(textInputAction: search)`, debounce 300 ms, clear button |
| Number | `keyboardType: TextInputType.numberWithOptions(decimal: true)`; iOS number pad lacks minus/decimal separators by locale: use formatter + validator |
| URL | `keyboardType: url`, `autocorrect: false` |

## Autofill

```dart
AutofillGroup(           // wrap related fields; commit on success
  child: Column(children: [emailField, passwordField]),
);
// after successful login/signup:
TextInput.finishAutofillContext();           // saves credentials; use shouldSave: false on failure
```
Android needs Autofill service enabled and `autofillHints`; iOS needs Associated Domains `webcredentials:example.com` for Password AutoFill linking (verify in your account). Passkeys: see auth skill.

## Focus and keyboard

```dart
final _email = FocusNode(); final _pass = FocusNode();
TextFormField(focusNode: _email, textInputAction: TextInputAction.next,
    onFieldSubmitted: (_) => _pass.requestFocus());
TextFormField(focusNode: _pass, textInputAction: TextInputAction.done,
    onFieldSubmitted: (_) => _submit());
```
- Dismiss: `onTapOutside: (_) => FocusManager.instance.primaryFocus?.unfocus()` or wrap in `GestureDetector(onTap: unfocus)`; for lists `ListView(keyboardDismissBehavior: ScrollViewKeyboardDismissBehavior.onDrag)`.
- Keep focused field visible: scrollable parent + `scrollPadding: EdgeInsets.only(bottom: 120)`.
- Bottom-sheet forms: `isScrollControlled: true`, `Padding(padding: EdgeInsets.only(bottom: MediaQuery.viewInsetsOf(context).bottom))`.
- `MediaQuery.viewInsetsOf(context)` instead of `MediaQuery.of` to limit rebuilds.
- Hardware keyboard (tablets/foldables/desktop): `Shortcuts`/`Actions` for Enter-to-submit, Tab traversal via `FocusTraversalGroup(policy: OrderedTraversalPolicy())` with `FocusTraversalOrder(order: NumericFocusOrder(n))`.

## Formatters

```dart
inputFormatters: [
  FilteringTextInputFormatter.allow(RegExp(r'[0-9.,]')),
  LengthLimitingTextInputFormatter(12),
  CurrencyFormatter(locale: 'en_US'),
]

class CurrencyFormatter extends TextInputFormatter {
  CurrencyFormatter({required String locale}) : _f = NumberFormat.decimalPattern(locale);
  final NumberFormat _f;
  @override
  TextEditingValue formatEditUpdate(TextEditingValue old, TextEditingValue next) {
    final digits = next.text.replaceAll(RegExp(r'[^0-9]'), '');
    if (digits.isEmpty) return next.copyWith(text: '');
    final text = _f.format(int.parse(digits));
    return TextEditingValue(text: text, selection: TextSelection.collapsed(offset: text.length));
  }
}
```
Parse with `_f.parse(text)` and convert to minor units: `(value * 100).round()` only for display input; keep arithmetic in integers. Formatting while typing interferes with IME composing: skip formatting when `next.composing.isValid` is true for CJK input.

## Dates and pickers

- `showDatePicker(context:, initialDate:, firstDate:, lastDate:, initialEntryMode: calendarOnly)`; store as UTC ISO-8601 date-only for birthdays/due dates (no timezone shift), instants as UTC with offset.
- Format with `DateFormat.yMMMd(Localizations.localeOf(context).toString())`.
- `showTimePicker` returns `TimeOfDay`; combine with date carefully around DST.
- Read-only picker field: `TextFormField(readOnly: true, onTap: pick, showCursor: false)` and keep `Semantics(button: true)`.

## Password UX

Show requirements inline as the user types, allow paste, allow ≥64 chars, do not forbid spaces, no composition rules beyond length (NIST style), show strength only as a hint. Offer "show password" toggle with `Semantics(label: ...)` and restore `obscureText` on blur if desired.

## Accessibility of inputs

- Use `InputDecoration.labelText` (persistent) rather than only `hintText`; `helperText` for constraints; `errorText` is announced by screen readers.
- Group related controls with `Semantics(container: true)`; radio/checkbox lists use `RadioListTile`/`CheckboxListTile` (bigger tap target and label).
- Min touch target 48dp (suffix icons: `IconButton` not bare `Icon`); contrast of error color ≥4.5:1; do not signal errors by color alone (icon + text).
- Text scaling to 200%: allow multiline labels, avoid fixed heights (`isDense` only with room).
- Provide `tooltip`/`semanticLabel` for clear and visibility icons.

## Rich text / mentions / paste

Use `TextEditingController.buildTextSpan` overrides sparingly; handle large paste with `LengthLimitingTextInputFormatter(maxLength, maxLengthEnforcement)`; sanitize pasted HTML before rendering; never `eval`/deep link from field contents.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Cursor jumps to start while formatting | formatter returns new selection incorrectly | set `selection` to end/computed offset |
| Autofill never offers password | no `AutofillGroup`/hints or missing domain association | add hints, associated domain |
| Keyboard stays open after navigation | focus not released | `FocusScope.of(context).unfocus()` before navigating |
| Decimal comma rejected | validator/formatter assumes `.` | locale-aware `NumberFormat.parse` |
| IME text broken (Chinese/Japanese) | formatter edits composing text | skip when `composing.isValid` |
| Field hidden by keyboard on tablet split-view | fixed layout | scroll + `viewInsets` |
| Paste truncated silently | `maxLength` w/o counter | show counter or helper |

## Checklist

- [ ] Each field has keyboardType, action, autofill hints, capitalization
- [ ] Focus order and Enter-to-submit verified with hardware keyboard
- [ ] Locale-aware parsing/formatting; money in minor units
- [ ] Labels persistent; error text accessible
- [ ] Tested at 200% text scale and with keyboard open
