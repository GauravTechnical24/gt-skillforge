# Gemini CLI

**Skills:** workspace `.gemini/skills/` or `.agents/skills/` (`.agents` wins in the same tier); user `~/.gemini/skills/` or `~/.agents/skills/`.
**Instructions:** Gemini CLI's context file is `GEMINI.md`. It can be configured to read `AGENTS.md`, but that setting was not verified here. Safe approach: keep `AGENTS.md` and add a `GEMINI.md` with the same core text, or the import syntax documented for your version.

## Install

```bash
python3 scripts/install.py --stacks node,express,typescript --tools agents --target .
python3 scripts/install.py --scope global --tools gemini
```

Choose stacks from [`stacks/README.md`](../../stacks/README.md). The common workflow skills are added automatically.

## Verify

Open a **new** chat and ask: "Which skills are available in this project?" Then give a small task and check that a skill is loaded (most tools show it in the transcript).

## Use

Start `gemini` in the project and describe the task; skills load by description.

## Notes

- Check the Gemini CLI docs for your version for the instruction-file settings.
