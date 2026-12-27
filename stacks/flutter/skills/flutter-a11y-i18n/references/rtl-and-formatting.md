# RTL, bidi and locale-aware formatting

Read when: supporting Arabic/Hebrew/Persian/Urdu, mixing LTR and RTL text, formatting dates/numbers/currency, handling fonts for scripts, or running pseudo-localization.
Targets: Flutter 3.50, `intl` (verify version). Imports via `material_ui` (verify).

## RTL layout checklist

| Use | Instead of |
|---|---|
| `EdgeInsetsDirectional.only(start: 16)` | `EdgeInsets.only(left: 16)` |
| `AlignmentDirectional.centerStart` | `Alignment.centerLeft` |
| `PositionedDirectional(start:)` | `Positioned(left:)` |
| `BorderRadiusDirectional.only(topStart:)` | `BorderRadius.only(topLeft:)` |
| `TextAlign.start/end` | `TextAlign.left/right` |
| `Row` order natural (flips automatically) | manual reversing children |
| `Icon(..., textDirection:)`/`Directionality` aware icons (`Icons.arrow_back` auto-mirrors via `matchTextDirection`) | separate left/right icons |
Do not mirror: media controls (play/pause), clocks, charts' time axis (usually), phone numbers, logos, checkmarks. Mirror: back/forward arrows, progress direction, sliders, list leading/trailing, navigation drawer side.

Force direction for testing: `Directionality(textDirection: TextDirection.rtl, child: ...)` or `locale: Locale('ar')`. Directional-agnostic gesture: swipe actions (`Dismissible`) use `DismissDirection.startToEnd` (direction-aware).

## Bidi text

- Mixed content (Arabic with English product names, numbers): wrap user-generated text in `Text(..., textDirection: TextDirection.ltr)` only when it is inherently LTR (emails, URLs, codes). Otherwise let Unicode bidi do it.
- Text fields for emails/phones in RTL: set `textDirection: TextDirection.ltr` and `textAlign: TextAlign.start`.
- Inserted LTR fragments inside RTL messages: ICU placeholders keep order; for punctuation issues insert Unicode marks (`\u200F` RLM / `\u200E` LRM) in the translation, not code.
- Use `intl`'s `Bidi.detectRtlDirectionality(text)` for user text with unknown direction (`Bidi.isRtlLanguage(code)`).
- Numerals: Arabic locales may show Arabic-Indic digits via `NumberFormat`; do not force Western digits unless product requires; keep data formats (IDs, OTP) as ASCII.

## Formatting

```dart
final loc = Localizations.localeOf(context).toString();           // e.g. 'de_DE'
NumberFormat.decimalPattern(loc).format(1234567.891);              // 1.234.567,891
NumberFormat.compact(locale: loc).format(1200000);                 // 1,2 Mio.
NumberFormat.currency(locale: loc, symbol: '€', decimalDigits: 2).format(amountMinor / 100);
NumberFormat.percentPattern(loc).format(0.256);
DateFormat.yMMMd(loc).format(date.toLocal());
DateFormat.jm(loc).format(time);                                   // 24h vs 12h by locale
DateFormat.yMMMMEEEEd(loc).format(date);
Intl.message / ARB for sentences; `DateFormat.relative` is not in intl: use own "x minutes ago" ARB plurals.
```
Rules:
- Convert integer minor units to display only at the edge: `amountMinor / 100` is fine for display, never for arithmetic. Currency decimals vary (JPY 0, KWD 3): use `NumberFormat.simpleCurrency(locale:, name: 'JPY')` or currency table; verify.
- Parse user input with `NumberFormat.decimalPattern(loc).parse(text)`; reject ambiguous input.
- Dates: persist UTC ISO-8601; display `toLocal()`; for date-only values (birthdays, due dates) store `yyyy-MM-dd` and never convert time zones.
- Time zones: `timezone` package for named zones when scheduling across zones (verify); `DateTime.now().timeZoneName` for display only.
- Lists: `intl` has no list formatter; use ARB with plural/select or a package (verify).
- Sorting: locale-aware collation is not in core Dart; for user-visible lists sort server-side or use a collation package (verify); `compareTo` is by code unit.
- Case: `toUpperCase()` is wrong for Turkish dotted I; use `toUpperCase()` only for IDs; for UI style via `TextStyle` not data; or `intl`'s locale-sensitive APIs (verify).
- Units/measurement: format via ARB; consider user preference (metric/imperial) separate from locale.

## Fonts and scripts

| Script | Notes |
|---|---|
| Arabic/Hebrew | provide fonts with full glyphs (Noto Sans Arabic, Heebo); check line height (taller) |
| CJK | system fallback fine; avoid letterSpacing; italic/bold synthesis ugly: choose weights present |
| Devanagari/Thai | tall glyphs clip with tight `height:`; leave default line height |
| Emoji | color emoji fallback; `fontFamilyFallback: ['NotoColorEmoji']` on web |
Set `TextStyle(height:)` sparingly; use `leadingDistribution`/`TextHeightBehavior` only after testing in each script. Bundle fonts that cover all supported locales, including web (web does not use system fonts reliably).

## Pseudo-localization

Add `app_en_XA.arb`? gen-l10n requires valid locale codes; use a debug-only transformer: `l10n.pseudo('Hello')` → `[Ĥéļļö !!!]` (accents + 40% padding) applied in `AppLocalizations` wrapper when `kDebugMode && pseudoFlag`. Verify nothing truncates, every string is externalized (unaccented text = hard-coded).

## Testing matrix

| Locale | Why |
|---|---|
| en | baseline |
| de | long words |
| ar (or he) | RTL, plurals (6 forms), digits |
| ja or zh | CJK line breaking, no spaces |
| ru or pl | complex plurals |
| tr | casing |
Golden/Widget tests for key screens in en, de, ar at text scale 1.0 and 2.0.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Padding wrong in RTL | `EdgeInsets.only(left:)` | directional variants |
| Back arrow points wrong way | custom image icon | `Icon(Icons.arrow_back)` or mirror image `matchTextDirection` |
| Currency symbol wrong | `NumberFormat.currency` default symbol by locale not currency | pass `name`/`symbol` from data |
| Parse failure `1,5` | `double.parse` | locale parse |
| Date off by one day | timezone conversion of date-only | keep date-only string |
| `Directionality` not found in test | missing `MaterialApp` | wrap in app |
| Broken Arabic joining | letterSpacing applied | `letterSpacing: 0` for Arabic |

## Checklist

- [ ] No `left/right` in layout code (grep `EdgeInsets.only(left`, `Alignment.centerLeft`, `Positioned(left`)
- [ ] Formatting through intl with active locale; parse symmetric
- [ ] Fonts cover all supported scripts, incl. web
- [ ] Pseudo-locale and RTL screenshots reviewed
- [ ] Dates stored UTC/ISO; date-only values untouched by TZ
