# Other AI tools and IDEs

Two open conventions cover most tools, so this kit works with tools it does not mention by name:

1. **`AGENTS.md`**: a plain Markdown instruction file at the project root, read by many agents. Check your tool's docs for "AGENTS.md" support.
2. **Agent Skills**: folders with a `SKILL.md` (name and description in frontmatter). Check your tool's docs for the folder it scans, then copy the skills there.

## Steps

1. Find out which of the two your tool supports and where it looks for skills (docs, settings, or the tool's own help).
2. If skills are supported: install to the shared folder and copy it to your tool's folder:
   ```bash
   python3 scripts/install.py --stacks <your stacks> --tools agents --instructions --target .
   cp -r .agents/skills/* <your tool's skills folder>/
   ```
3. If only a rules or instructions file is supported: paste the text of `AGENTS.md` into it (about 650 to 1,000 tokens), and paste a skill body into the chat when you need that skill. Do not paste every skill: that is what progressive loading avoids.
4. JetBrains IDEs, Zed, Aider, Cline, Roo Code, Continue and similar: follow the same two steps with their documented rules or instructions file. This kit does not claim tested support for them.

## Make a new tool a first-class target

Add its folders to `SKILL_DIRS` in `scripts/install.py`, add a guide to `docs/tools/`, and send a pull request with the doc page that confirms the paths.
