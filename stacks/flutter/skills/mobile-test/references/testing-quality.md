# Testing, Quality Assurance and Release Gates

## 1. Test pyramid

| Test type | What it proves | Typical target |
|---|---|---|
| Unit | One class/function's behavior | Validators, mappers, use cases, controllers |
| Repository/service | Data boundary behavior | Mapping, HTTP error conversion, cache rules |
| Widget | UI rendering and interaction | Forms, loading/error/empty states |
| Integration | App workflows work together | Login → create record → list → update |
| Platform/manual | Native behavior and device experience | Permissions, notifications, biometrics, purchase flows |

Flutter's official testing guidance describes unit, widget, and integration tests and their confidence/cost trade-offs. Aim for many fast tests plus integration tests for critical journeys.

## 2. Test naming

Use descriptive behavior names:
```dart
group('CustomerRepository', () {
  test('returns mapped customers when service succeeds', () async {});
  test('returns network failure when service is unavailable', () async {});
});
```

Organize tests by feature/layer, mirroring production code where useful.

## 3. Test doubles

- **Fake:** working lightweight implementation, e.g. in-memory repository.
- **Mock:** verifies interactions when interaction itself matters.
- **Stub:** returns configured values.
- Prefer fakes for state/repository behavior when practical.
- Avoid over-verifying implementation details; assert observable outcomes.

## 4. Example repository test

```dart
class FakeCustomerService implements CustomerService {
  FakeCustomerService(this.response);
  final List<CustomerDto> response;

  @override
  Future<List<CustomerDto>> fetchCustomers() async => response;
}

void main() {
  test('maps remote DTOs into domain customers', () async {
    final repository = CustomerRepositoryImpl(
      FakeCustomerService([
        const CustomerDto(id: 'c1', fullName: 'Asha Patel'),
      ]),
    );

    final result = await repository.getCustomers();

    expect(result, isA<Ok<List<Customer>>>());
    expect((result as Ok<List<Customer>>).value.single.name, 'Asha Patel');
  });
}
```

Adapt test framework and types to the actual project.

## 5. Required scenarios

### ViewModel/state controller
- Initial state.
- Loading state.
- Success with data.
- Empty result.
- Failure.
- Retry.
- Duplicate submit.
- Request race/stale response.
- Disposal/cancellation where applicable.

### Repository
- Successful mapping.
- Malformed response.
- Timeout/network failure.
- Unauthorized/forbidden.
- Cache hit/miss.
- Remote/local precedence.
- Partial failures.
- Retry and idempotency.
- Conflict resolution.

### Widget
- Correct initial rendering.
- User input and validation.
- Button disabled while saving.
- Loading/error/empty/content states.
- Accessibility labels/semantics.
- Text scaling and narrow/wide layouts.
- Keyboard and scrolling behavior.

### Offline/sync
- Offline create/update/delete.
- App termination with pending operations.
- Retry after connectivity restoration.
- Duplicate operation delivery.
- Authentication expiry during sync.
- Conflict and permanent rejection.
- Delete tombstone handling.
- Server reconciliation.

### Critical workflows
- Authentication and logout.
- Account switching and data isolation.
- Payments/subscriptions (sandbox and backend verification).
- Data export/deletion.
- Permission denial and recovery.

## 6. Useful commands

```bash
dart format .
flutter analyze
flutter test
flutter test --coverage
flutter test integration_test
flutter build apk --release
flutter build appbundle --release
flutter build ios --release
```

Use only commands relevant to enabled platforms. Some integration tests require a connected emulator/device and configured signing/build tooling. Do not run release builds with production secrets in an untrusted environment.

## 7. CI quality gate

Recommended stages:
1. Checkout and install pinned Flutter SDK.
2. Restore dependency cache.
3. `flutter pub get`.
4. Format check.
5. Static analysis.
6. Unit/widget tests.
7. Build configured target(s).
8. Dependency/security/license checks.
9. Integration tests on suitable runners/devices.
10. Archive artifacts and test reports.
11. Release only after approval and signing checks.

## 8. Coverage policy

Coverage is a diagnostic, not a quality score. Prioritize critical business rules, authorization boundaries, financial state transitions, synchronization, and error handling. A high percentage of shallow tests is not a substitute for meaningful assertions.

## 9. Release checklist

- Version/build number updated.
- Release flavor and API endpoint verified.
- No debug logging or test credentials.
- Signing and provisioning verified.
- Permissions and privacy disclosures reviewed.
- App icons, launch screen, localization, and accessibility reviewed.
- Crash reporting/analytics privacy checked.
- Android/iOS builds installed and smoke-tested.
- Store policy and SDK requirements rechecked.
- Rollback/hotfix and incident contacts known.
- Build output and symbols stored securely.
