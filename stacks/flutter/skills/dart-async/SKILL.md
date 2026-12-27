---
name: dart-async
description: Use for Dart async code: Future, Stream, isolates, cancellation, timers, debounce, background work, and avoiding jank, leaks and races in Flutter apps.
---

# Dart concurrency

Dart is single-threaded per isolate: `async` does not move work off the UI thread. CPU-heavy work needs an isolate.

## Always

- `await` every Future or wrap in `unawaited(...)` with a comment. Enable lint `unawaited_futures`.
- After any `await` in a widget, check `if (!context.mounted) return;` before using `context`. In notifiers use `ref.mounted` (Riverpod 3) where available.
- Every `StreamSubscription`, `Timer`, `AnimationController`, `TextEditingController`, `FocusNode`, `ScrollController` is created in `initState`/provider and cancelled in `dispose`/`ref.onDispose`.
- Parallel independent calls: `await (a(), b()).wait` (records) or `Future.wait`; do not `await` in a loop when calls are independent.
- Timeouts on every network call (`.timeout(...)`); cancel via the client's token (`CancelToken` for Dio).
- JSON of more than ~100 KB, image processing, crypto, sorting large lists: `Isolate.run`.
- Never block with sync I/O (`readAsStringSync`) on the UI isolate.
- Platform channels and plugins run on the main isolate unless the plugin documents otherwise (background isolates need `BackgroundIsolateBinaryMessenger`).

## Verify

`flutter analyze` (unawaited_futures, cancel_subscriptions, close_sinks) and a widget test that disposes the widget mid-request and expects no exception.

## References

| File | Read when |
|---|---|
| `references/futures-streams.md` | Future error handling, lifecycle, StreamSubscription basics |
| `references/concurrency-patterns.md` | debounce, latest-wins, retry, cancellation, zones, async tests |
| `references/isolates-and-background.md` | Isolate.run, worker isolates, sendable types, WorkManager/BGTask |
