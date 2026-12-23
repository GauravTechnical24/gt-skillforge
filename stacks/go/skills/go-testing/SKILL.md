---
name: go-testing
description: Use when writing Go tests, benchmarks or fuzz tests: table-driven tests, subtests, testify or stdlib asserts, httptest, fakes, testing/synctest, race and coverage.
---
# Go testing

## Basics
- `foo_test.go` next to `foo.go`; package `foo` for white-box, `foo_test` for black-box (preferred for public API).
- Table-driven with subtests:
```go
func TestParse(t *testing.T) {
    tests := []struct{ name, in string; want int; wantErr bool }{
        {"ok", "42", 42, false},
        {"empty", "", 0, true},
    }
    for _, tc := range tests {
        t.Run(tc.name, func(t *testing.T) {
            t.Parallel()
            got, err := Parse(tc.in)
            if (err != nil) != tc.wantErr { t.Fatalf("err=%v", err) }
            if got != tc.want { t.Errorf("got %d, want %d", got, tc.want) }
        })
    }
}
```
- Failure messages show input, got and want. `t.Fatalf` stops, `t.Errorf` continues. Compare structs with `cmp.Diff` (`go-cmp`) or `reflect.DeepEqual`; `testify` is fine if the project already uses it.
- `t.Helper()` in helpers, `t.Cleanup()` for teardown, `t.TempDir()`, `t.Setenv()`, `testing.T.Context()` where available.

## Isolation
- Depend on small interfaces so you can pass fakes; hand-written fakes beat generated mocks for most cases.
- HTTP: `httptest.NewRecorder` for handlers, `httptest.NewServer` for clients. Databases: real Postgres via Testcontainers or a docker-compose service for integration tests, guarded by `testing.Short()` or a build tag.
- Time: inject a clock or use `testing/synctest` (fake time in a bubble) for timers, tickers and concurrency; do not `time.Sleep`.
- Golden files in `testdata/` with an `-update` flag.

## Running
`go test ./...` · `go test -race -count=1 ./...` · `go test -run TestParse/empty -v ./pkg` · `go test -cover -coverprofile=c.out ./... && go tool cover -func=c.out`. Use `-shuffle=on` in CI to catch order dependence.

## Benchmarks and fuzzing
```go
func BenchmarkParse(b *testing.B) { for b.Loop() { Parse("42") } }   // b.Loop (Go 1.24+)
func FuzzParse(f *testing.F) { f.Add("42"); f.Fuzz(func(t *testing.T, s string){ _, _ = Parse(s) }) }
```
`go test -bench . -benchmem`; compare with `benchstat`. Fuzz parsers and decoders; commit found crashers under `testdata/fuzz`.

## Rules
Bug fix = failing test first · test behavior and error paths, not private details · no network or real clocks in unit tests · no shared mutable globals between tests · all tests pass with `-race`.
