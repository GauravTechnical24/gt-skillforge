# Practical Code Examples

Read when: you need Result, repository, Riverpod, optimistic update or command-pattern code.

These examples show patterns, not a complete runnable project. Replace illustrative types with your project's chosen packages and verified APIs.

## 1. Result type

```dart
sealed class Result<T> {
  const Result();
}

final class Ok<T> extends Result<T> {
  const Ok(this.value);
  final T value;
}

final class Err<T> extends Result<T> {
  const Err(this.failure);
  final AppFailure failure;
}

sealed class AppFailure {
  const AppFailure();
  String get userMessage;

  const factory AppFailure.network(String message) = NetworkFailure;
  const factory AppFailure.validation(String message) = ValidationFailure;
  const factory AppFailure.unknown() = UnknownFailure;
}

final class NetworkFailure extends AppFailure {
  const NetworkFailure(this.message);
  final String message;
  @override
  String get userMessage => 'Please check your connection and try again.';
}

final class ValidationFailure extends AppFailure {
  const ValidationFailure(this.message);
  final String message;
  @override
  String get userMessage => message;
}

final class UnknownFailure extends AppFailure {
  const UnknownFailure();
  @override
  String get userMessage => 'Something went wrong. Please try again.';
}
```

Use pattern matching to force callers to handle both success and failure:
```dart
switch (result) {
  case Ok<Customer>(:final value):
    // update state
  case Err<Customer>(:final failure):
    // expose a safe message and log diagnostics
}
```

## 2. Repository contract

```dart
abstract interface class OrderRepository {
  Future<Result<Order>> createOrder(CreateOrderRequest request);
  Stream<List<Order>> watchOrders();
}
```

The repository contract expresses application behavior, not a specific HTTP or database package.

## 3. Riverpod integration guidance

Riverpod is an optional implementation choice. Verify the exact major version installed before using APIs. Keep providers in the composition/feature boundary and keep repositories independent of Riverpod.

Illustrative Notifier-style example (adapt to the installed Riverpod version):

```dart
class OrdersState {
  const OrdersState({
    this.items = const [],
    this.isLoading = false,
    this.error,
  });

  final List<Order> items;
  final bool isLoading;
  final String? error;
}

class OrdersController extends Notifier<OrdersState> {
  late final OrderRepository _repository;

  @override
  OrdersState build() {
    _repository = ref.watch(orderRepositoryProvider);
    return const OrdersState();
  }

  Future<void> load() async {
    state = OrdersState(items: state.items, isLoading: true);
    final result = await _repository.getOrders();

    switch (result) {
      case Ok<List<Order>>(:final value):
        state = OrdersState(items: value);
      case Err<List<Order>>(:final failure):
        state = OrdersState(
          items: state.items,
          error: failure.userMessage,
        );
    }
  }
}
```

Provider declarations differ by Riverpod version and code-generation choice. Confirm the current API in official package docs before copying into a real project. Avoid treating this snippet as a version-pinned template.

## 4. Optimistic update

```dart
Future<void> setFavorite(String itemId, bool nextValue) async {
  final previous = state;
  state = state.copyWith(
    items: updateFavorite(previous.items, itemId, nextValue),
    pendingIds: {...previous.pendingIds, itemId},
  );

  final result = await repository.setFavorite(itemId, nextValue);

  switch (result) {
    case Ok<Item>(:final value):
      state = state.replaceItem(value).removePending(itemId);
    case Err<Item>():
      // Restore only if this operation is still the latest for this item.
      if (state.operationVersion(itemId) == previous.operationVersion(itemId)) {
        state = previous;
      } else {
        state = state.removePending(itemId);
      }
      state = state.copyWith(errorMessage: 'Could not update. Try again.');
  }
}
```

The helper methods are illustrative. Production code should use operation IDs/versioning or serialize writes to avoid an older failed request undoing a newer user action.

## 5. Command pattern

Use a command when several actions need a consistent lifecycle (`running`, `error`, `completed`) and duplicate execution prevention. A command is not mandatory when the state-management library already models async actions cleanly.

```dart
class AsyncAction<T> {
  AsyncAction(this._run);
  final Future<Result<T>> Function() _run;

  bool isRunning = false;
  Result<T>? result;

  Future<Result<T>?> execute() async {
    if (isRunning) return null;
    isRunning = true;
    try {
      result = await _run();
      return result;
    } finally {
      isRunning = false;
    }
  }

  void clearResult() => result = null;
}
```

A real UI integration must notify/listen to changes, handle disposal, and decide how errors are presented. Avoid using this simplified class as-is without a reactive wrapper.

## 6. Form validation

Keep simple field-level validation near the form; put cross-field/business validation in a reusable validator or domain rule when shared. Always validate again on the backend.

## 7. Payment workflow state

```dart
enum PaymentStatus {
  draft,
  pendingVerification,
  confirmed,
  failed,
  reversed,
}
```

The client may create a local pending record, but only trusted backend/provider verification can transition it to `confirmed`.
