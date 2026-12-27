# Dart command-line tools

Read when: writing a Dart CLI or build/automation script: argument parsing, IO, config, process execution, packaging and tests.
Targets: Dart 3.14, `args`, `path`, `io`, `cli_util`, `mason_logger` (optional), `test`. Versions: `dart pub add`. Source: dart.dev/tutorials/server/cmdline.

## Project layout

```
my_cli/
  bin/my_cli.dart          # tiny: `Future<void> main(List<String> a) async => exitCode = await runCli(a);`
  lib/src/{commands,services,models}/...
  lib/my_cli.dart          # public exports
  test/
  pubspec.yaml             # executables: { my_cli: }   (for pub global activate)
```
`pubspec.yaml`: `executables:\n  my_cli:` exposes `bin/my_cli.dart` as `my_cli` after `dart pub global activate`.

## CommandRunner

```dart
class App extends CommandRunner<int> {
  App() : super('my_cli', 'Does useful things.') {
    argParser..addFlag('verbose', abbr: 'v', negatable: false, help: 'More logs.')
             ..addFlag('version', negatable: false);
    addCommand(SyncCommand());
  }
  @override Future<int?> runCommand(ArgResults r) async {
    if (r['version'] as bool) { stdout.writeln(packageVersion); return 0; }
    return super.runCommand(r);
  }
}
class SyncCommand extends Command<int> {
  @override final name = 'sync';
  @override final description = 'Sync files to a remote.';
  SyncCommand() { argParser..addOption('target', mandatory: true, help: 'Remote URL')..addFlag('dry-run'); }
  @override Future<int> run() async {
    final target = argResults!['target'] as String;
    final dry = argResults!['dry-run'] as bool;
    stderr.writeln('syncing to $target');
    return 0;
  }
}
Future<int> runCli(List<String> args, {StringSink? out}) async {
  try { return await App().run(args) ?? 0; }
  on UsageException catch (e) { stderr..writeln(e.message)..writeln(e.usage); return 64; }
  on CliFailure catch (e) { stderr.writeln('error: ${e.message}'); return 1; }
}
```
Return codes to `main`, which sets `exitCode` (don't call `exit()` inside libraries; it skips cleanup and breaks tests).

## IO and UX

| Topic | Rule |
|---|---|
| Output | results to stdout, logs/progress to stderr; `--json` machine mode; no ANSI when `!stdout.hasTerminal` or `NO_COLOR` set |
| Input | `stdin.readLineSync()` for prompts only when `stdin.hasTerminal`; accept values via flags/env for CI |
| Files | `path` package for joins; `File.writeAsString(flush: true)`; write atomically (temp file + rename); respect `--dry-run` |
| Config | precedence: flags > env > project file (`.my_cli.yaml`, parse with `yaml`) > user config (`~/.config/my_cli/`, use `cli_util`) > defaults |
| Processes | `Process.run('git', ['status'])` with args list (never a shell string with user input); check `exitCode`; stream long ones with `Process.start` + `inheritStdio` |
| Network | `package:http`, timeouts, retry; proxies from env (`HttpClient.findProxy` defaults to env `HTTPS_PROXY`) |
| Signals | `ProcessSignal.sigint.watch().listen(...)` for cleanup |
| Progress | simple spinner/`mason_logger`; avoid in non-tty |

## Exit codes

0 success · 1 general failure · 2 misuse of shell builtins/unused · 64 usage error (sysexits `EX_USAGE`) · 65 data error · 66 no input · 69 service unavailable · 73 cannot create output · 74 IO error · 78 config error. Document them in `--help`/README.

## Distribution

| Method | Command | Notes |
|---|---|---|
| pub global | `dart pub global activate my_cli` | needs Dart SDK; pub.dev, git (`--source git <url>`), path |
| Native binary | `dart compile exe bin/my_cli.dart -o build/my_cli` | per-OS build in CI matrix; no SDK needed; ~5-10 MB; no cross-OS compile (verify `--target-os` support in current SDK) |
| AOT snapshot | `dart compile aot-snapshot` → `dartaotruntime x.aot` | smaller, needs runtime of same version |
| JIT snapshot | `dart compile jit-snapshot` | faster startup for scripts |
| Homebrew/Scoop/winget | package the exe + checksums | release assets on GitHub; `sha256sum` |
Embed version: generate `lib/src/version.dart` from pubspec (`build_version` package or a script), or use `--define=APP_VERSION=1.2.3` with `String.fromEnvironment` at compile (`dart compile exe -DAPP_VERSION=1.2.3`).
Release workflow: matrix (ubuntu/macos/windows) → compile → `tar/zip` → checksums → GitHub Release (with approval) → update formula.
Sign macOS/Windows binaries if distributed broadly (see the desktop packaging reference for the commands).

## Testing

```dart
test('sync dry-run prints plan', () async {
  final out = StringBuffer();
  final code = await runCli(['sync', '--target', 'x', '--dry-run'], out: out); // runCli takes injectable sinks
  expect(code, 0);
  expect(out.toString(), contains('would sync'));
});
```
Prefer dependency injection: pass `IOSink out/err`, `FileSystem` (package `file`: `MemoryFileSystem`), `ProcessManager` (package `process`: fake) into commands. Golden-file tests for `--help`. End-to-end: `Process.run('dart', ['run', 'bin/my_cli.dart', ...])` in a temp dir.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Script hangs after finishing | open stdin listener/timer/socket | cancel/close; `exit` only in `main` |
| Garbled output in CI | ANSI codes | detect tty/`NO_COLOR` |
| Works on macOS, fails Windows | path separators, shell quoting, line endings | `path`, arg lists, `\n` tolerant |
| Unicode errors on Windows | console codepage | set UTF-8 output, `stdout.encoding` |
| `compile exe` binary can't read assets | no package resources at runtime | embed as Dart string consts/generate code, or ship files next to binary |
| Huge `dart run` startup | JIT warmup | compile snapshot/exe |

## Checklist

- [ ] `--help`, `--version`, documented exit codes, stdout/stderr separation
- [ ] IO injected for tests; no `exit()` in libraries
- [ ] No shell-string process calls with user input
- [ ] Release binaries built per OS with checksums
