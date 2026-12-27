---
name: flutter-a11y-i18n
description: Use for Flutter accessibility and localization: Semantics, TalkBack/VoiceOver, tap targets, text scaling, contrast, ARB/gen-l10n, plurals, RTL, locale switching, date/number formatting and a11y tests.
---

# Flutter Accessibility and Localization

Targets: Flutter 3.50, `flutter_localizations` + `intl` (gen-l10n), WCAG 2.2 AA as the bar. Verify exact package versions with `flutter pub add`.

## Quick rules (accessibility)

- Every interactive or informative element has a text alternative: built-in widgets (buttons, `ListTile`, `TextField` with `labelText`) already do; custom `GestureDetector`/`InkWell` visuals need `Semantics(button: true, label: ...)` or use a real button.
- Touch targets ≥48×48dp (Android) / 44×44pt (iOS); extend hit area with padding, not visual size.
- Text scales to 200% without clipping, overlap or hidden actions: no fixed heights on text containers; test at `textScaler: TextScaler.linear(2.0)`.
- Contrast ≥4.5:1 body, ≥3:1 large text and UI components/focus indicators; never convey meaning by color alone.
- Announce dynamic changes: `Semantics(liveRegion: true)` for inline status; `SemanticsService` announcements for transient events (verify current method: `sendAnnouncement` replaced `announce` in recent Flutter).
- Logical focus/traversal order follows reading order; use `FocusTraversalGroup`/`OrdinalSortKey` only to fix real problems.
- Decorative images: `excludeFromSemantics: true`; meaningful images: `semanticLabel`. Group related text with `MergeSemantics`; hide duplicates with `ExcludeSemantics`.
- Respect `MediaQuery.disableAnimationsOf`, `boldTextOf`, `highContrastOf`, `invertColorsOf`; no auto-playing motion >5 s without a pause control.
- Errors: associate text with the field (`errorText`), not just red borders; move focus/announce on submit failure.
- Run automated guideline tests plus manual TalkBack and VoiceOver passes for each release.

## Quick rules (localization)

- All user-visible strings in ARB files (gen-l10n); zero literals in widgets; `l10n.yaml` committed; template ARB is the source of truth with `@key` descriptions and placeholders.
- ICU `plural`/`select` for counts and gender; never concatenate translated fragments or build plurals with `if`.
- Format dates, numbers, currency with `intl` and the active locale; store UTC/ISO and minor units; display locally.
- Layout with directional APIs (`EdgeInsetsDirectional`, `AlignmentDirectional`, `start`/`end`) so RTL works; test Arabic/Hebrew.
- Locale resolution: supported list + fallback; user override persisted; update on system change; set `Intl.defaultLocale` only deliberately.
- Android `localeFilters`/iOS `CFBundleLocalizations` match supported locales; localize app name/permission strings natively too.
- Allow 30–40% text expansion (German, Finnish); test pseudo-locale.
- Backend error codes map to localized messages client-side; do not display raw server text.

## Decision table

| Need | Use |
|---|---|
| Static UI strings | gen-l10n (ARB) |
| Server-driven/dynamic content | server returns per-locale content or keys; format on client |
| Translators/workflow | ARB export to TMS (Lokalise/Crowdin/Weblate), CI check for missing keys |
| In-app language picker | provider with `Locale?`, `null` = system |
| Per-app language (Android 13+) | `locale_config.xml` + system settings integration (verify) |
| Accessibility regression tests | `meetsGuideline(...)`, semantics finders, goldens at 2.0x |

## References

| File | Read when |
|---|---|
| `references/accessibility.md` | Semantics recipes, focus, screen reader behavior, text scale, contrast, motion, platform settings, test automation, audit checklist |
| `references/localization-arb.md` | l10n.yaml, ARB syntax, plurals/select, placeholders, locale switching, CI checks, native-side strings |
| `references/rtl-and-formatting.md` | RTL layout, bidi text, number/date/currency formatting, fonts/scripts, pseudo-localization, translator handoff |
