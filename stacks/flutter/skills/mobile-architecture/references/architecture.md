# Flutter Application Architecture

Read when: designing or reviewing layers, DTO/entity/UI state, DI, error states.

## 1. Core idea in plain language

Architecture is the set of boundaries that decides where code belongs and how parts communicate. Good architecture makes a change local: changing an API client should not force changes to screen widgets; changing a screen should not change database code.

Flutter's current guidance emphasizes two primary areas:
- **UI layer:** Views and ViewModels.
- **Data layer:** Repositories and Services.

A **domain/logic layer** is optional and should be added when business rules need a separate home.

## 2. Dependency direction

```text
User action
    ↓
View / Widget
    ↓ calls
ViewModel / State Controller
    ↓ uses
Repository interface / repository
    ↓ uses
Service interfaces
    ↓
HTTP API | SQL database | key-value store | platform SDK | files
```

Data flows back upward as models/state. Lower layers must not import presentation widgets.

### Responsibilities

| Component | Owns | Must not own |
|---|---|---|
| View | Layout, accessibility, animation, event forwarding | API calls, SQL, business rules |
| ViewModel/controller | UI state, presentation transformations, user action orchestration | HTTP implementation details, SQL queries |
| Domain/use case (optional) | Complex business rules and workflows | Flutter widget code |
| Repository | Source of truth, caching, mapping, retries, synchronization policy | Widget layout |
| Service | External-system interaction | Cross-feature business workflow |
| DTO/entity | Serialization or persistence representation | UI behavior |

A repository can use multiple services. A ViewModel can use multiple repositories. Repositories should not depend on each other; combine cross-repository workflows in a ViewModel or domain use case.

## 3. Feature-first structure

A practical starting structure:

```text
lib/
  app/
    app.dart
    bootstrap.dart
    router/
    config/
  core/
    errors/
    networking/
    database/
    storage/
    logging/
    platform/
    design_system/
    utils/
  features/
    authentication/
      data/
        models/
        services/
        repositories/
      domain/                 # optional
        entities/
        use_cases/
      presentation/
        state/
        screens/
        widgets/
    customers/
      data/
      domain/
      presentation/
    orders/
      data/
      domain/
      presentation/
  l10n/
  main_development.dart
  main_staging.dart
  main_production.dart

test/
  core/
  features/
integration_test/
```

Use feature-first organization for product work, and organize each feature internally by layer. Do not create empty folders simply to match a template. Small features may omit `domain/` or even a separate service if the abstraction adds no value.

## 4. Data models: do not confuse DTO, entity, and UI state

- **DTO:** mirrors remote API JSON. May contain nullable or awkward backend fields.
- **Database model/entity:** mirrors local storage schema.
- **Domain model:** represents meaningful application data.
- **UI state:** contains exactly what a view needs, such as `isSaving`, validation messages, filtered rows, or empty-state flags.

Map explicitly at boundaries. Avoid leaking raw JSON maps into widgets.

Example:

```dart
class CustomerDto {
  const CustomerDto({required this.id, required this.fullName});

  final String id;
  final String fullName;

  factory CustomerDto.fromJson(Map<String, dynamic> json) {
    return CustomerDto(
      id: json['id'] as String,
      fullName: json['full_name'] as String,
    );
  }
}

class Customer {
  const Customer({required this.id, required this.name});

  final String id;
  final String name;
}

extension CustomerDtoMapper on CustomerDto {
  Customer toDomain() => Customer(id: id, name: fullName);
}
```

Real code should validate untrusted payloads, account for absent/null fields, and use generated serialization only when it improves safety and maintainability.

## 5. Repository and service example

```dart
abstract interface class CustomerService {
  Future<List<CustomerDto>> fetchCustomers();
}

abstract interface class CustomerRepository {
  Future<Result<List<Customer>>> getCustomers();
}

class CustomerRepositoryImpl implements CustomerRepository {
  CustomerRepositoryImpl(this._service);

  final CustomerService _service;

  @override
  Future<Result<List<Customer>>> getCustomers() async {
    try {
      final dtos = await _service.fetchCustomers();
      return Ok(dtos.map((dto) => dto.toDomain()).toList(growable: false));
    } on NetworkException catch (error) {
      return Err(AppFailure.network(error.message));
    } on FormatException {
      return const Err(AppFailure.invalidResponse());
    }
  }
}
```

`NetworkException`, `AppFailure`, `Result`, `Ok`, and `Err` are illustrative project types; define them consistently. Do not duplicate catch-and-wrap code at every layer.

## 6. Presentation state

Prefer a single immutable state object once a screen has multiple related fields.

```dart
class CustomerListState {
  const CustomerListState({
    this.customers = const [],
    this.isLoading = false,
    this.errorMessage,
  });

  final List<Customer> customers;
  final bool isLoading;
  final String? errorMessage;

  CustomerListState copyWith({
    List<Customer>? customers,
    bool? isLoading,
    String? errorMessage,
    bool clearError = false,
  }) {
    return CustomerListState(
      customers: customers ?? this.customers,
      isLoading: isLoading ?? this.isLoading,
      errorMessage: clearError ? null : (errorMessage ?? this.errorMessage),
    );
  }
}
```

For nullable fields, a production `copyWith` may need a sentinel or generated immutable data class so callers can intentionally set a field to null.

### ViewModel with framework-neutral logic

```dart
class CustomerListController {
  CustomerListController(this._repository);

  final CustomerRepository _repository;
  CustomerListState state = const CustomerListState();

  Future<void> load() async {
    state = state.copyWith(isLoading: true, clearError: true);
    final result = await _repository.getCustomers();

    switch (result) {
      case Ok<List<Customer>>(:final value):
        state = CustomerListState(customers: value);
      case Err<List<Customer>>(:final failure):
        state = state.copyWith(
          isLoading: false,
          errorMessage: failure.userMessage,
        );
    }
  }
}
```

This controller is intentionally framework-neutral. Connect it to Riverpod, Provider, Bloc, or another state solution through an adapter/provider. The state library should notify the UI; the repository remains independent of it.

## 7. State management selection

Choose based on team familiarity, complexity, lifecycle, testability, and current package maintenance:
- Flutter SDK `ChangeNotifier`/`Listenable`: straightforward and built in.
- Riverpod: dependency injection and reactive providers; verify the exact installed major version and current APIs.
- Bloc/Cubit: explicit event/state approach and structured workflows.
- Signals or other libraries: consider only after compatibility and ecosystem review.

Do not mix multiple state-management systems without a clear boundary. State-management tools do not replace repositories.

## 8. Dependency injection

Construct dependencies at the application composition root. Prefer constructor injection.

```dart
class OrdersController {
  OrdersController({required OrderRepository repository})
      : _repository = repository;

  final OrderRepository _repository;
}
```

Avoid:
```dart
// Avoid creating hidden dependencies inside a screen/controller.
final dio = Dio();
final database = AppDatabase();
```

Use providers/container registrations to construct concrete services and repositories. Tests inject fakes.

## 9. Routing and navigation

- Centralize route names/definitions when the app has multiple flows or deep links.
- Validate route parameters and handle missing/invalid IDs.
- Keep authorization decisions on the backend; client route guards are UX, not security.
- Handle Android back behavior, iOS navigation expectations, restoration needs, and web URL semantics.
- Deep links must validate destination and input; never trust an incoming URL as authorization.

Select a routing package only after verifying current support and requirements.

## 10. Error states

Every data-driven screen should deliberately handle:
- Initial/loading.
- Success with content.
- Empty success.
- Recoverable error with retry.
- Offline/stale data where relevant.
- Unauthorized/session expired.
- Partial failure where multiple independent panels load.

Never show raw exception text to end users. Log safe diagnostic details and show a user-friendly message.

## 11. SOLID in Flutter

- **S — Single Responsibility:** a widget renders; a repository owns data consistency; a service talks to one external source.
- **O — Open/Closed:** extend through composition/interfaces rather than repeatedly editing unrelated code.
- **L — Liskov Substitution:** a fake/in-memory repository should honor the same contract as the real repository.
- **I — Interface Segregation:** define small interfaces around actual consumer needs.
- **D — Dependency Inversion:** high-level logic depends on abstractions, not concrete Dio/SQLite/plugin classes.

Apply principles pragmatically. Do not create interfaces for every class if there is no meaningful substitution or test boundary.

## 12. Architecture decision record (ADR)

For decisions that affect many features, record:
- Context/problem.
- Decision.
- Alternatives considered.
- Consequences/trade-offs.
- Date and owner.
Examples: state management, database, offline conflict policy, routing, authentication model.
