# AGENTS.md (Go)
Stack: Go 1.27 (1.26 still supported) · modules · `log/slog` · `net/http`
Commands: `gofmt -l .` · `go vet ./...` · `go test -race ./...` · `govulncheck ./...`
Rules: handle every error, wrap with `%w`; accept interfaces, return structs; `context.Context` first param, always cancelled; no goroutine without an owner and a stop condition; no global mutable state.
Skills to use: go-core, go-concurrency, go-web-api, go-testing.
