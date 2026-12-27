# Serialization and data models

Read when: defining DTOs/entities, choosing json_serializable vs freezed vs manual, handling unions, dates, money, enums, and versioned local JSON.
Targets: Dart 3.14, json_serializable, freezed 3.x (verify), `decimal`/integers for money.

## Choose

| Approach | Use | Cost |
|---|---|---|
| Manual `fromJson` with pattern matching | few small models, no codegen wanted | boilerplate |
| json_serializable | many DTOs, plain classes | build_runner |
| freezed + json_serializable | immutable models, unions, copyWith | build_runner |
| Dart records | internal tuples only | no JSON |
| Generated protocol (Serverpod) / OpenAPI client | contract-owned models | regeneration |
Keep DTO ≠ entity ≠ UI state. DTOs mirror the wire; entities are the domain; UI state is presentation.

## Manual, Dart 3 style (no codegen)

```dart
class NoteDto {
  const NoteDto({required this.id, required this.title, this.status = NoteStatus.unknown, required this.createdAt});
  final String id; final String title; final NoteStatus status; final DateTime createdAt;

  factory NoteDto.fromJson(Map<String, dynamic> j) {
    if (j case {'id': final Object id, 'title': final String title, 'created_at': final String created}) {
      return NoteDto(id: '$id', title: title, createdAt: DateTime.parse(created).toUtc(),
          status: NoteStatus.values.asNameMap()[j['status']] ?? NoteStatus.unknown);
    }
    throw const FormatException('NoteDto: invalid shape');
  }
}
```
`FormatException` is mapped to `ParseFailure` at the repository boundary.

## json_serializable options

```dart
@JsonSerializable(fieldRename: FieldRename.snake, explicitToJson: true, checked: true)
class UserDto {
  UserDto({required this.id, required this.displayName, this.avatarUrl, this.role = Role.member});
  final String id; final String displayName; final String? avatarUrl;
  @JsonKey(unknownEnumValue: Role.member) final Role role;
  factory UserDto.fromJson(Map<String, dynamic> j) => _$UserDtoFromJson(j);
  Map<String, dynamic> toJson() => _$UserDtoToJson(this);
}
```
Set globals in `build.yaml` rather than repeating. Custom converters: `JsonConverter<DateTime, String>` for non-standard formats; `JsonConverter<int, Object>` when the API sometimes returns number strings.

## Unions and polymorphic JSON

```dart
@Freezed(unionKey: 'type', unionValueCase: FreezedUnionCase.snake, fallbackUnion: 'unknown')
sealed class FeedItem with _$FeedItem {
  const factory FeedItem.post({required String id, required String text}) = PostItem;
  const factory FeedItem.ad({required String id, required String campaign}) = AdItem;
  const factory FeedItem.unknown() = UnknownItem;
  factory FeedItem.fromJson(Map<String, dynamic> j) => _$FeedItemFromJson(j);
}
```
Always include a fallback variant so new server types do not crash old clients; UI hides unknown items.

## Dates, time zones, money, ids

| Type | Rule |
|---|---|
| Instants | ISO-8601 UTC strings; parse `.toUtc()`; display `.toLocal()` with intl |
| Date-only | keep `yyyy-MM-dd` string/`DateTime.utc(y,m,d)`; never apply zone conversion |
| Durations | integer seconds/millis, named in field (`duration_ms`) |
| Money | integer minor units + ISO currency code; never `double` (use `decimal` package only for rates) |
| Ids | `String` (UUID/ULID/numeric-as-string); do not parse to int unless sure |
| Large ints | JSON numbers >2^53 lose precision on web; send as strings |
| Enums | by stable wire name via `@JsonValue`; unknown fallback |
| Booleans from legacy APIs | converter accepting `0/1/"true"` |

## Local JSON blobs (cache/draft)

Version them: `{"v":2,"data":{…}}`; migrate on read (`switch (v)`), discard on unknown newer version; never persist sensitive entities in prefs; cap size.

## Equality and collections

Entities override `==`/`hashCode` (freezed/Equatable/records) because Riverpod filters updates with `==`. Use `List.unmodifiable`/immutable collections in state; no in-place mutation.

## Isolate parsing

Payloads >100 KB or lists >1000 items: `Isolate.run(() => parse(body))` or dio's background transformer; pass `String`/`TransferableTypedData`, return plain objects (sendable). Do not capture providers/closures with non-sendable state.

## Testing

Fixtures for typical, minimal, and hostile payloads (missing optional, extra fields, unknown enum, null where non-null, wrong type); round-trip `toJson/fromJson` for outbound DTOs; golden JSON snapshots for request bodies.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| `type 'int' is not a subtype of 'String'` | ID type changes | tolerant converter |
| New server enum crashes app | strict enum | `unknownEnumValue` |
| Off-by-one-day birthdays | date-only converted through zones | date-only type |
| Totals off by cents | double arithmetic | minor units |
| Freezed build error after upgrade | modifiers | `abstract`/`sealed` |
| Large JSON freezes UI | parsing on main isolate | isolate |

## Checklist

- [ ] DTO/entity/UI state separate; mappers tested
- [ ] Unknown enum/union fallbacks
- [ ] UTC instants, date-only strings, minor-unit money
- [ ] Hostile-payload tests
- [ ] Generated files excluded from lint and never hand-edited
