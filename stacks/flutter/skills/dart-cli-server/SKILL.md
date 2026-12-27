---
name: dart-cli-server
description: Use for pure Dart command-line tools, shelf/Dart Frog/Serverpod backends, shared Dart packages, pub workspaces, compile to native, Docker and publishing to pub.dev.
---

# Dart CLI, server and packages

For Flutter UI code use the Flutter skills. This one covers code with no `package:flutter` dependency.

## Quick rules

- Start with `dart create -t console|package|server-shelf <name>`; commit `pubspec.lock` for apps/CLIs/servers, not for libraries.
- Keep shared domain/model code in a pure Dart package (no `dart:ui`, no `package:flutter`) so server, CLI and app reuse it. Check with `dart pub deps` that Flutter is not a transitive dependency.
- Multi-package repos: pub workspaces (`workspace:` in root `pubspec.yaml`, `resolution: workspace` in members; Dart ≥ 3.6) or melos for scripts (verify).
- CLIs: parse with `package:args` (`CommandRunner`), exit codes (`exit(64)` usage, `1` failure), stdout for results, stderr for logs, `--help`, `--version`, `--json` for machines. Never print secrets.
- Servers: `shelf` + `shelf_router` for lean services, Dart Frog for file-routed APIs, Serverpod for typed full-stack RPC/ORM; pick one per service and stick with it.
- Servers must handle graceful shutdown (`ProcessSignal.sigterm`), health endpoints, structured JSON logs, timeouts, request size limits, CORS allowlist, and config from environment variables.
- Compile for deployment: `dart compile exe bin/server.dart -o build/server` (self-contained, no cross-compile unless using `--target-os/--target-arch` supported by your SDK: verify) or `aot-snapshot` + `dartaotruntime`; use multi-stage Docker.
- Isolates for CPU work; one isolate per request is not scaling: use a worker pool or multiple server processes behind a load balancer (`shared: true` on `HttpServer.bind`).
- Test with `package:test`; test handlers as functions (`Handler(Request)`), no network needed; use `shelf_test_handler`/in-memory fakes.
- Version and publish libraries with semver, `CHANGELOG.md`, dartdoc, `dart pub publish --dry-run`; automated publishing from tags via OIDC on pub.dev (verify).
- Lints: `package:lints/recommended` (pure Dart) or `very_good_analysis` (verify); `dart format`, `dart analyze --fatal-infos` in CI.

## Decision table

| Need | Choose |
|---|---|
| One-off script | `dart run tool.dart`, or `dart` single-file with `#!/usr/bin/env dart` |
| Distributable CLI | `dart compile exe`, release binaries per OS in CI, or `dart pub global activate` from pub.dev/git |
| Small REST service | shelf + shelf_router |
| Many routes, DX | Dart Frog (verify maintenance) |
| Flutter-first full stack with generated client, ORM, auth, streaming | Serverpod |
| Shared models + validation | pure Dart package + json_serializable/freezed |

## References

| File | Read when |
|---|---|
| `references/cli-tools.md` | building CLIs: args, IO, config, exit codes, compile/distribute, testing |
| `references/server-shelf.md` | HTTP services with shelf: structure, middleware, auth, DB, logging, Docker, deploy |
| `references/packages-workspaces.md` | shared packages, pub workspaces, versioning, lints, publishing, private registries |
