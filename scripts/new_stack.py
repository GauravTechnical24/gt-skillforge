#!/usr/bin/env python3
"""Scaffold a new stack: python3 scripts/new_stack.py <name> --category language|frontend|backend|mobile|database --title "Title"
Creates stacks/<name>/{stack.json, AGENTS.md, skills/<name>-core/SKILL.md}. Fill in the TODOs, then run
python3 scripts/gen_docs.py && python3 scripts/validate.py ."""
import argparse, json, re, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("name")
ap.add_argument("--category", required=True, choices=["mobile", "frontend", "backend", "language", "database"])
ap.add_argument("--title", required=True)
a = ap.parse_args()
if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.name):
    sys.exit("name must be lowercase letters, digits and hyphens")
root = Path(__file__).resolve().parent.parent / "stacks" / a.name
if root.exists():
    sys.exit(f"{root} already exists")
(root / "skills" / f"{a.name}-core").mkdir(parents=True)
(root / "stack.json").write_text(json.dumps({
    "title": a.title, "category": a.category,
    "summary": "TODO: one sentence on what this stack covers.",
    "verified": "YYYY-MM-DD",
    "versions": ["TODO: current version, release date, source-backed facts only"],
    "sources": ["TODO: official release or docs URL"],
    "prompts": ["TODO: a realistic prompt a user would type"],
}, indent=2) + "\n")
(root / "AGENTS.md").write_text(f"# AGENTS.md ({a.title})\nStack: TODO\nCommands: TODO\nRules: TODO (max ~300 tokens in total)\nSkills to use: {a.name}-core.\n")
(root / "skills" / f"{a.name}-core" / "SKILL.md").write_text(
    f"---\nname: {a.name}-core\ndescription: Use when TODO describe the tasks that should trigger this skill.\n---\n# {a.title}\n\nTODO: imperative rules, checklists, commands. Keep under 150 lines; move rarely needed detail to references/.\n")
print(f"Created {root}. Next: edit the TODOs, then run gen_docs.py and validate.py.")
