# UI review checklist and platform polish

Read when: reviewing a screen/PR for UI quality, preparing a release, or fixing "feels off" issues (spacing, motion, platform conventions, input handling).
Targets: Flutter 3.50, Android 17 / iOS 27, Material 3. Use alongside the theming, adaptive and a11y/i18n skills.

## 10-minute review pass

| # | Check | How |
|---|---|---|
| 1 | Matches design/system; only theme tokens | grep `Color(0x`, `fontSize:`, magic `EdgeInsets` numbers outside tokens |
| 2 | All states present | state matrix: loading, empty, error, offline, pending |
| 3 | Width classes: 360, 600, 840, 1200 wide | resize in Chrome or emulators; no overflow, no stretched content |
| 4 | Text scale 1.0 / 1.5 / 2.0, bold text | system settings or test override |
| 5 | Light + dark + high contrast | switch themes; check contrast of custom colors |
| 6 | RTL | `locale: Locale('ar')` quick run |
| 7 | Keyboard open | fields visible, submit reachable, no bottom overflow |
| 8 | Safe areas | notch, gesture bar, edge-to-edge Android 15+ |
| 9 | Orientation/fold/split-screen | state preserved |
| 10 | Screen reader | labels, order, state announcements |
| 11 | Back behavior | system back, predictive back, unsaved-change guard |
| 12 | Performance feel | scroll in profile mode, no jank on first navigation |

## Spacing and layout

- 4/8 dp grid; consistent screen padding by window class; related items closer than unrelated.
- Align baselines for icon+text rows (`crossAxisAlignment: center`), consistent icon sizes (24, 20 compact).
- Minimum touch target 48dp; gap ≥8dp between tappables.
- Text: ≤ ~75 characters per line on wide screens (constrain width); titles wrap rather than truncate.
- Avoid nested scrollables in the same direction; avoid cards inside cards.

## Motion and feedback

- Press states on every tappable (`InkWell`/buttons); immediate response (<100 ms) even if the action is async.
- Transitions 200–300 ms; no motion for motion's sake; honor reduce-motion.
- Loading: skeleton or inline progress; never a blocking spinner for optimistic actions.
- Haptics only for meaningful confirmation.

## Platform conventions

| Area | Android | iOS |
|---|---|---|
| Back | system back/predictive back; `PopScope` for guards | edge-swipe back (Cupertino transitions); no custom back unless needed |
| Dialogs | Material; `showAdaptiveDialog` renders Cupertino on iOS | |
| Scrolling | clamping/glow per `ScrollBehavior` | bouncing |
| Switches/pickers | `.adaptive` constructors where native feel matters | |
| Share/permissions | system sheets, rationale before request | `Info.plist` usage strings localized |
| Status/nav bars | edge-to-edge with transparent bars, icon brightness by theme | safe areas, home indicator |
| Haptics/sounds | system defaults | |
Deviate from platform patterns only with a product reason.

## Input and focus

- `textInputAction` and next-field focus; submit on done; dismiss keyboard on scroll/tap outside.
- Hardware keyboard: Tab order sensible, Enter submits, Esc closes dialogs, visible focus ring.
- Mouse/trackpad on tablets/desktops: hover feedback, scrollbars, right-click menus where useful.

## Images and icons

- Provide 1x/2x/3x or vector (SVG via `flutter_svg`/icon fonts); WebP for photos; `cacheWidth/Height` in lists; `Hero` placeholders; alt text for meaningful images.
- Icons consistent set; `Icon(semanticLabel:)` or tooltip when standalone.

## Content and copy

Sentence case, verbs on buttons ("Save changes"), specific errors with next step, no raw exception text, no jargon; numbers/dates localized; empty states motivate action; placeholders not a substitute for labels.

## Performance sanity (UI side)

`const` widgets, `ListView.builder`, `select` on providers, no `Opacity` on big subtrees, image sizes, avoid `IntrinsicHeight` in lists, avoid rebuilding whole screen per keystroke. Verify in `--profile` on a mid-range Android; see the perf skill for profiling.

## Release-level UI QA matrix

| Axis | Values |
|---|---|
| Devices | small phone, large phone, small tablet, large tablet, foldable (folded/unfolded/half-open) |
| OS | min supported Android/iOS, latest |
| Settings | font scale 100/150/200%, bold text, dark, high contrast, reduce motion, RTL, largest display size |
| Network | online, slow 3G, offline, flaky |
| Inputs | touch, hardware keyboard, mouse, screen reader |
Record screenshots per screen for key states (compact + expanded, light + dark) for the PR/release notes.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Looks right on one phone only | fixed sizes | constraints + window classes |
| Text cut off in German/200% | fixed heights | flexible layout |
| Dark mode illegible | hard-coded colors | `onSurface` roles |
| Buttons too small on tablet mouse? | touch sizes only | keep 48dp, add hover/focus |
| Double status bar padding | `SafeArea` + AppBar insets | one source of inset handling |
| Keyboard hides field | non-scrollable layout | scroll + insets |
| iOS feels Android | forced Material everywhere | adaptive widgets where it matters |

## Checklist

- [ ] 12-point pass done and results noted
- [ ] No token violations or deprecated APIs
- [ ] QA matrix executed for release builds
- [ ] Screenshots attached for states and sizes
