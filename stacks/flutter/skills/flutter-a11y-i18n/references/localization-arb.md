# Localization with gen-l10n and ARB

Read when: setting up localization, writing ARB messages (plurals, select, placeholders), switching locale at runtime, enforcing translation completeness in CI, or localizing native-side strings.
Targets: Flutter 3.50, `flutter_localizations` (SDK), `intl` (flutter pub add intl). With `material_ui`, localization delegates may come from the new package (verify names).

## Setup

```
flutter pub add flutter_localizations --sdk=flutter
flutter pub add intl
```
`pubspec.yaml`: `flutter: generate: true`. `l10n.yaml`:
```yaml
arb-dir: lib/l10n
template-arb-file: app_en.arb
output-localization-file: app_localizations.dart
output-class: AppLocalizations
nullable-getter: false
untranslated-messages-file: build/l10n_untranslated.json
# synthetic-package is deprecated; generated files land in lib/l10n (commit them or generate in CI consistently)
```
```dart
MaterialApp.router(
  localizationsDelegates: AppLocalizations.localizationsDelegates,
  supportedLocales: AppLocalizations.supportedLocales,
  locale: ref.watch(localeControllerProvider),         // null = system
  localeResolutionCallback: (device, supported) => ...  // optional custom fallback
)
extension L10nX on BuildContext { AppLocalizations get l10n => AppLocalizations.of(this); }
```
Generate: `flutter gen-l10n` (also runs on `flutter run/build`).

## ARB syntax

```json
{
  "@@locale": "en",
  "appTitle": "Notes",
  "@appTitle": { "description": "App name shown in task switcher" },
  "greeting": "Hello, {name}!",
  "@greeting": { "placeholders": { "name": { "type": "String", "example": "Ana" } } },
  "itemCount": "{count, plural, =0{No items} =1{1 item} other{{count} items}}",
  "@itemCount": { "placeholders": { "count": { "type": "int", "format": "compact" } } },
  "lastSeen": "Last seen {date}",
  "@lastSeen": { "placeholders": { "date": { "type": "DateTime", "format": "yMMMd" } } },
  "price": "Total: {amount}",
  "@price": { "placeholders": { "amount": { "type": "double", "format": "currency", "optionalParameters": { "symbol": "€", "decimalDigits": 2 } } } },
  "inviteStatus": "{gender, select, female{She invited you} male{He invited you} other{They invited you}}",
  "@inviteStatus": { "placeholders": { "gender": { "type": "String" } } }
}
```
`app_de.arb`, `app_ar.arb`, ... contain translations only (no `@` metadata needed except `@@locale`). Use usage: `context.l10n.itemCount(n)`, `context.l10n.greeting(user.name)`. Locale-specific plural categories (zero/one/two/few/many/other) are required by some languages (Arabic, Polish, Russian): translators must supply them.

Rules: keys camelCase and semantic (`signInButton`, not `button1`); one sentence = one message; keep markup out (use rich-text composition with separate keys for link text); describe context in `@key.description`; never reuse a key for different meanings (homographs).

## Dynamic locale switching

```dart
@Riverpod(keepAlive: true)
class LocaleController extends _$LocaleController {
  @override
  Locale? build() {
    final code = ref.watch(settingsRepoProvider).readString('locale');
    return code == null ? null : Locale.fromSubtags(languageCode: code.split('-').first, countryCode: code.contains('-') ? code.split('-').last : null);
  }
  Future<void> set(Locale? l) async { state = l; await ref.read(settingsRepoProvider).writeString('locale', l?.toLanguageTag()); }
}
```
Picker lists languages by native name (Deutsch, العربية); includes "System default". After change: `MaterialApp` rebuilds; also send `Accept-Language` from the HTTP client interceptor using the current locale.

## Native-side strings

| Item | Where |
|---|---|
| Android app name | `res/values-xx/strings.xml` (`app_name`) |
| Android per-app language | `res/xml/locale_config.xml` + manifest `android:localeConfig` (Android 13+) (verify) |
| Android resource filter | `android { defaultConfig { resourceConfigurations/ androidResources.localeFilters += listOf("en","de") } }` (verify DSL for AGP 9) |
| iOS display name | `InfoPlist.strings` in each `xx.lproj` (`CFBundleDisplayName`, permission usage descriptions) |
| iOS supported locales | `CFBundleLocalizations` array in Info.plist (otherwise Flutter falls back to English) |
| Store listings | Play Console/App Store Connect per language |
| Push notification text | server-side per user locale, or loc-keys with client strings (APNs `loc-key`) |

## Server messages and errors

Prefer error codes (`email_taken`) mapped to ARB messages. If the backend localizes (Laravel `lang/` files, `Accept-Language`), still keep a client fallback for unknown codes. Do not parse English messages.

## CI checks

```
flutter gen-l10n
dart run tool/check_l10n.dart      # fails if build/l10n_untranslated.json has entries for locales marked complete
git diff --exit-code lib/l10n      # when generated files are committed
```
Also grep for hard-coded strings in widgets (`Text('`) with an allow-list (`dart_code_metrics`/custom lint, `flutter_lints` has none): `grep -RnE "Text\\('[A-Za-z]" lib/features`.

## Translator workflow

Export ARB (source `app_en.arb`) to a TMS; import translated ARBs; keep `description`s and `examples`; freeze keys at release; screenshots for context. Machine translation: review for plurals, placeholders order (placeholders can be reordered in translation), and tone.

## Testing

```dart
Widget wrap(Widget c, Locale l) => MaterialApp(locale: l, localizationsDelegates: AppLocalizations.localizationsDelegates, supportedLocales: AppLocalizations.supportedLocales, home: c);
testWidgets('plural 0/1/n', (t) async {
  await t.pumpWidget(wrap(const Counter(count: 0), const Locale('en')));
  expect(find.text('No items'), findsOneWidget);
});
```
Run widget tests per locale (en, de, ar) for overflow; golden per locale for key screens.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `AppLocalizations` null/not found | delegates not set or context above `MaterialApp` | pass delegates; use `Builder` below app |
| Plural shows `other` for 1 | wrong ICU syntax (`=1` vs `one`) or locale missing | check braces, supply categories |
| New key missing at runtime | forgot `gen-l10n` or stale generated files | regenerate in CI |
| iOS shows English only | `CFBundleLocalizations` missing | add locales |
| Locale change not applied | `locale:` not bound to state | provider-driven |
| Cut-off German text | fixed widths | flexible layout, test long locale |
| Date shows wrong order | hard-coded format string | `DateFormat.yMd(locale)` / ARB `format` |

## Checklist

- [ ] No literals in UI; every key has description/placeholders typed
- [ ] ICU plurals and selects; no string concatenation
- [ ] Locale picker persisted; `Accept-Language` aligned
- [ ] Native name/permission strings localized for each locale
- [ ] CI blocks missing translations and stale generated files
