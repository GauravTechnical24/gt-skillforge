# Component API design, composition and UI libraries
Read when: designing reusable React components or a design system, choosing between compound components/slots/render props, typing props, or picking headless UI primitives.
Targets: React 19.2 + TypeScript 5/6/7. Headless libraries: Radix UI, React Aria Components, Base UI, Ark UI (check React 19 support and current majors with `npm view`: verify).

## Props design
| Rule | Example |
|---|---|
| Native passthrough | `type ButtonProps = React.ComponentProps<"button"> & { variant?: "primary" \| "ghost" }` (includes `ref` in 19) |
| Variants as unions, not booleans | `variant: "primary" \| "danger"` not `isPrimary`/`isDanger` |
| Discriminated props for mutually exclusive modes | `{ asLink: true; href: string } \| { asLink?: false; onClick: () => void }` |
| Controlled + uncontrolled | `value`/`onValueChange` and `defaultValue` |
| Callbacks named `onX`, receive the new value | `onChange(next)` |
| `children` for content, named props for slots | `icon`, `footer` as `ReactNode` |
| Polymorphism sparingly | `asChild` (Radix `Slot`) beats generic `as` typing |
```tsx
export function Button({ variant = "primary", className, ...rest }: ButtonProps) {
  return <button {...rest} className={cn(styles.btn, styles[variant], className)} />;   // ref flows via rest in React 19
}
```
Don't spread unknown props onto DOM elements from a non-native-wrapping component; always default `type="button"` for non-submit buttons.

## Composition patterns
| Pattern | Use when |
|---|---|
| Children + slots | layout components (Card, PageHeader) |
| Compound components with context | related parts share state (Tabs, Accordion, Select) |
| Render props / function children | caller controls rendering of each item (virtual lists) |
| Custom hook | share logic without UI |
| HOC | rarely (legacy/cross-cutting wrappers) |
```tsx
const TabsCtx = createContext<{ value: string; setValue: (v: string) => void } | null>(null);
export function Tabs({ defaultValue, children }: { defaultValue: string; children: React.ReactNode }) {
  const [value, setValue] = useState(defaultValue);
  return <TabsCtx value={{ value, setValue }}>{children}</TabsCtx>;       // React 19: context as provider
}
Tabs.List = TabList; Tabs.Trigger = TabTrigger; Tabs.Panel = TabPanel;
```
Prefer headless primitives for complex widgets rather than writing your own (roving focus, typeahead, ARIA).

## State ownership
Components own UI state (open, hover); parents own domain state. Support controlled mode for anything form-like. Avoid `useEffect` to sync props into state. Reset via `key`.

## Styling strategy
Follow the repo: Tailwind (with `cva`/`tailwind-variants` + `cn`), CSS Modules, or vanilla-extract/Panda (zero-runtime). Tokens for color/space/radius; `className` accepted and merged last; no runtime CSS-in-JS for new RSC projects (needs client boundary + runtime cost). Expose `data-state`/`data-variant` attributes for styling hooks.

## Performance hygiene
Don't create components inside components; stable keys; avoid anonymous heavy objects as context values (Compiler handles); virtualize lists > ~200 rows (`@tanstack/react-virtual`); lazy-load heavy widgets (`React.lazy` + `Suspense`); avoid layout-causing re-measure loops.

## Headless/UI kit choice
| Need | Pick |
|---|---|
| Accessible primitives you style yourself | Radix UI / Base UI / Ark UI |
| Strongest accessibility + i18n + date/number inputs | React Aria Components |
| Pre-styled, copy-in components | shadcn/ui (Radix/Base UI + Tailwind; you own the code) |
| Data grids | TanStack Table (headless) / AG Grid |
| Date picker | React Aria / `react-day-picker` |
| Rich text | Tiptap/Lexical/Slate (client-only, lazy) |
| Toasts | `sonner` or primitives with `aria-live` |
Check each for React 19 peer support and SSR/RSC friendliness (client components need `"use client"` wrappers).

## Overlays
Prefer native `<dialog>` and `popover`, or the headless libs: focus trap, Esc, scroll lock, inert background, return focus, portal to `body`. Don't build your own focus trap unless necessary.

## Documentation and tests
Storybook (or Ladle) stories per state; docs list props, a11y behaviour, keyboard map; tests per component: roles, keyboard, controlled/uncontrolled, error states; visual regression for tokens/variants; type tests for polymorphic props.

## Pitfalls
| Symptom | Cause | Fix |
|---|---|---|
| `ref` doesn't reach DOM (old code) | `forwardRef` missing in React 18 patterns | React 19: pass `ref` as prop |
| Boolean-prop explosion | variants as flags | union variants + slots |
| Props leak to DOM (`React does not recognize...`) | spreading custom props | destructure custom props first |
| Context re-renders everything | one fat context | split by update frequency; selectors via store |
| Component can't be styled | no `className`/`style` passthrough | accept and merge |
| Inaccessible custom select | DIY listbox | headless primitive or native `select` |
| Types too clever, slow | deep polymorphism | `asChild` + simple props |

## Checklist
- [ ] Native props pass through; sensible defaults; variants as unions
- [ ] Controlled + uncontrolled where applicable
- [ ] Complex widgets use vetted headless primitives
- [ ] Stories + a11y/keyboard tests per component
- [ ] No components defined inside components
