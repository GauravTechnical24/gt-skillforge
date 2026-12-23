# Token optimization

## How the kit saves tokens
1. **Progressive disclosure.** The agent sees only each skill's name and description until a task matches; then it loads the body; references load on demand.
2. **Short always-on files.** The core `AGENTS.md` is about 650 tokens (limit 900) and each stack adds under 300. Everything else is a skill.
3. **Small bodies.** Skills are capped at 150 lines; detail lives in `references/`.
4. **Narrow descriptions** (≤220 chars) so many skills can be installed cheaply.

Measure it: `python3 scripts/validate.py .`

## What you can do
- **Install only your stack.** Idle cost scales with the number of installed skills (about 40 tokens each). Every stack is independent; use `--stacks` for whole stacks and `--skills` for exact control.
- **One task per chat.** Long histories cost more every turn. Restart after a feature is merged; keep decisions in `docs/adr/`.
- **Plan first** for anything over ~3 files (approve a short plan, then build).
- **Give pointers, not pastes:** "see `src/lib/auth.ts:40`" beats pasting the file.
- **Ignore noise.** Add build output, lockfiles, generated code and big assets to the tool's ignore file (`.cursorignore`, `.gitignore`-respecting tools, `.claudeignore`-style settings where supported).
- **Filter command output** (`| tail -n 40`) and ask for diffs, not whole files.
- **Choose models by task:** cheaper/faster models for search, formatting and boilerplate; stronger models for design and debugging.
- **Keep skills sharp:** delete skills you never use; tighten descriptions; split a skill that grows past 150 lines into body + reference.
- **Codex specifics:** skill metadata is capped to a share of the context window; trimming installed skills helps there.
- **Claude Code specifics:** very long CLAUDE.md files cost tokens every session; prefer skills for procedures.

## Budgets enforced by CI
core AGENTS.md ≤900 tokens · stack AGENTS.md ≤300 tokens · stacks never name each other's skills · generated READMEs up to date · description ≤220 chars · SKILL.md ≤150 lines · no empty `references/` · no dangling reference links · unique skill names.
