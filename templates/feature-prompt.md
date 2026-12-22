# Feature Prompt Template (use for every new feature)

Copy everything in the block below, fill the brackets, and paste it to your AI agent. Delete lines that do not apply instead of leaving them blank.

```
Task: Implement [Feature Name]

Objective
Describe the exact feature and expected outcome in 1–3 sentences. Name the user and the problem.

Existing Context
* Framework / versions: (e.g., Next.js 16 + React 19.2 + TypeScript, or Flutter 3.50 + Riverpod 3)
* Relevant module: (path)
* Existing behavior: (what happens today)
* Related files: (paths the agent should read first)
* Existing architecture: (pattern to follow, similar feature to copy)

Required Behavior
1. [Requirement]
2. [Requirement]
3. [Requirement]

UI Requirements
* Screen/layout: (design link or description)
* Components: (reuse these existing ones)
* Responsive behavior: (compact / medium / expanded)
* Loading/error/empty states:
* Accessibility: (labels, 48dp targets, contrast, text scale, reduce-motion)

Business Rules
* [Rule]
* [Rule]

Technical Constraints
* Reuse existing architecture and components.
* Do not change unrelated features.
* Do not add dependencies without justification.
* Follow existing API and database contracts.
* Use official documentation for uncertain APIs.
* Platforms in scope: (Android / iOS / both). Min OS: (...)

Acceptance Criteria
* [Expected result — testable]
* [Expected result — testable]
* [Expected result — testable]

Workflow
1. Inspect relevant existing code.
2. Identify reusable components.
3. Produce a concise plan if the task is complex.
4. Implement the feature.
5. Run relevant checks and tests.
6. Fix verified issues.
7. Report modified files and validation results.

Expected Output
Working implementation that satisfies the requirements without unnecessary refactoring.
```

---

## Why this prompt works (prompt-engineering notes)

| Section | Purpose | Common mistake |
|---|---|---|
| Objective | Fixes the target outcome | Describing implementation instead of outcome |
| Existing Context | Saves tokens; prevents the agent inventing structure | Leaving it out, so the agent reads the whole repo |
| Required Behavior | Numbered, atomic, verifiable | Vague verbs like "improve" |
| UI Requirements | Forces all states and accessibility | Only describing the happy path |
| Business Rules | Domain logic the code cannot reveal | Assuming the agent knows your business |
| Technical Constraints | Prevents scope creep | Omitting "do not change unrelated features" |
| Acceptance Criteria | Defines done; agent can self-check | Criteria that cannot be tested |
| Workflow | Enforces inspect → plan → implement → verify | Letting the agent code before reading |
| Expected Output | Sets the reporting contract | Not asking for validation results |

## Tips

- **Point to a model:** "Follow the pattern in `lib/features/orders/`" beats a paragraph of description.
- **Say what must not change:** public APIs, DB schema, deep links.
- **One feature per prompt.** Split big work into sequenced prompts, each with its own acceptance criteria.
- **Include failing cases:** offline, 401, empty list, permission denied, rotation.
- **Ask for evidence:** "report the commands you ran and their output summary."
- **Iterate:** if the result misses, add the missing constraint to the prompt, not a new paragraph of chat.

## Filled example

```
Task: Implement "Reorder previous meal" on the order history screen

Objective
Let a signed-in customer tap "Reorder" on a past order to add the same items to the cart, so repeat orders take one tap.

Existing Context
* Framework / versions: Flutter 3.50, Dart 3.14, Riverpod 3, go_router
* Relevant module: lib/features/orders/
* Existing behavior: Order history lists past orders read-only; cart lives in lib/features/cart/
* Related files: orders/presentation/order_history_screen.dart, cart/application/cart_notifier.dart, orders/domain/order.dart
* Existing architecture: feature-first; notifiers call repositories; copy the pattern of cart_notifier.dart

Required Behavior
1. Each order card shows a "Reorder" button.
2. Tapping adds all still-available items to the cart and navigates to the cart.
3. Unavailable items are skipped and listed in a dialog after adding.

UI Requirements
* Screen/layout: button at the bottom of each order card (Figma: Orders/History-v3)
* Components: existing PrimaryButton, AppDialog
* Responsive behavior: card grid 2 columns at ≥ 840dp
* Loading/error/empty states: button shows progress while checking availability; error snackbar with retry
* Accessibility: semantic label "Reorder order #<id>", 48dp target

Business Rules
* Prices use the current menu price, not the historical price.
* Maximum 20 line items per cart.

Technical Constraints
* Reuse existing architecture and components.
* Do not change unrelated features.
* No new dependencies.
* Use existing GET /menu/availability endpoint; do not change it.

Acceptance Criteria
* Reorder adds available items with correct quantities.
* Skipped items are reported to the user.
* Cart limit message appears when exceeded.
* Unit tests for the notifier, widget test for the button states.

Workflow / Expected Output: as in the template.
```
