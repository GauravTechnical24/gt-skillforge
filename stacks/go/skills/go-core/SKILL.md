---
name: go-core
description: Use when writing or reviewing Go 1.26/1.27 code: package layout, errors, interfaces, generics (including generic methods), slices/maps, modules, tooling and go fix modernizers.
---
# Go core

## Versions
Go 1.27 (2026-08-19) is current; Go 1.25 is out of support. New in 1.27: generic methods (a method may declare its own type parameters), `encoding/json/v2`, a `uuid` package, promoted-field names in struct literals, goroutine leak profiles. Go 1.26 rewrote `go fix` into the home of modernizers: run `go fix ./...` after upgrading to adopt current idioms. `go mod init` writes a go line one release behind the toolchain. Check `go version` and `go.mod` before using new features.

## Layout
```
cmd/<app>/main.go    # thin: parse config, wire, run
internal/<pkg>/      # private packages
go.mod  go.sum
```
Small packages named by what they provide (`user`, `billing`), not `utils`/`common`. No cyclic imports; depend inward. `internal/` for everything not meant to be imported by others.

## Style
- `gofmt`/`goimports` always. Short names in small scopes, descriptive for exported API. Doc comment on every exported symbol, starting with its name.
- **Errors are values**: return `error` last; handle immediately; add context with `fmt.Errorf("load config: %w", err)`; test with `errors.Is`/`errors.As`; define sentinel or typed errors for callers that branch. Do not log *and* return the same error. No `panic` for normal control flow.
- **Interfaces**: define them where they are *used*, keep them small (1-3 methods), accept interfaces and return concrete types. Do not create an interface with one implementation "just in case".
- Zero values should be useful. Constructors `NewX(...)` only when needed; functional options for many optional settings.
- `context.Context` is the first parameter of anything that does I/O or may block; never store it in a struct; derive with `WithTimeout`/`WithCancel` and `defer cancel()`.
- Generics: use for containers and algorithms over many types (`slices`, `maps`, `cmp` packages first); not for plain polymorphism where an interface is clearer.
- Use the standard library first: `slices`, `maps`, `strings.Builder`, `errors.Join`, `log/slog`, `net/http`, `encoding/json`, `testing`, `sync/atomic`. `for i := range n` and range-over-func iterators are available.
- Pre-allocate slices when size is known (`make([]T, 0, n)`); beware aliasing of sub-slices and `append` sharing capacity. Maps are not safe for concurrent writes.
- `defer` in loops runs at function end; close resources in a helper function. Check `Close()` errors on writers.

## Tooling (run before done)
`gofmt -l .` · `go vet ./...` · `go test -race ./...` · `staticcheck ./...` or `golangci-lint run` · `govulncheck ./...` · `go mod tidy` (commit go.mod and go.sum).

## Dependencies
Prefer stdlib; pin with go.mod; `go get pkg@version`, never `@latest` in scripts; review new modules (maintenance, license, size). `go work` only for local multi-module development, not committed unless intentional.

## Do not
Ignore errors with `_` unless commented; use `init()` for logic; use global mutable state; use reflection or `unsafe` without a measured need.
