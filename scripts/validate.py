#!/usr/bin/env python3
"""Validate skills and report token budgets. Exit 1 on errors. Usage: python3 scripts/validate.py [repo_root]

Checks: frontmatter, names, descriptions, size limits, dangling references/, secrets,
AGENTS.md budgets, stack isolation (a stack must not name skills of another stack),
and that generated stack READMEs are up to date (python3 scripts/gen_docs.py regenerates them).
"""
import json, re, subprocess, sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
tok = lambda s: len(s) // 4
errs, warns = [], []
names, rows, owner = {}, [], {}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SECRET_RE = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")

core = root / "common/AGENTS.md"
a = tok(core.read_text()) if core.exists() else 0
if a > 900:
    errs.append(f"common/AGENTS.md is ~{a} tokens (>900)")

groups = {"common": root / "common/skills"}
for d in sorted((root / "stacks").iterdir()):
    if not d.is_dir():
        continue
    groups[d.name] = d / "skills"
    for need in ("README.md", "AGENTS.md", "stack.json"):
        if not (d / need).exists():
            errs.append(f"stacks/{d.name}: missing {need}")
    ag = d / "AGENTS.md"
    if ag.exists() and tok(ag.read_text()) > 300:
        errs.append(f"stacks/{d.name}/AGENTS.md is ~{tok(ag.read_text())} tokens (>300)")
    if (d / "stack.json").exists():
        try:
            m = json.loads((d / "stack.json").read_text())
            for k in ("title", "category", "summary", "versions", "sources", "prompts"):
                if k not in m:
                    errs.append(f"stacks/{d.name}/stack.json: missing '{k}'")
        except Exception as e:
            errs.append(f"stacks/{d.name}/stack.json: invalid JSON ({e})")

for group, sdir in groups.items():
    if not sdir.is_dir():
        errs.append(f"{group}: no skills/ folder")
        continue
    for sk in sorted(sdir.glob("*/SKILL.md")):
        owner[sk.parent.name] = group

for group, sdir in groups.items():
    for sk in sorted(sdir.glob("*/SKILL.md")):
        text = sk.read_text()
        rel = sk.relative_to(root)
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if not m:
            errs.append(f"{rel}: frontmatter must start at line 1")
            continue
        fm = dict(re.findall(r"^([A-Za-z][\w-]*):\s*(.*)$", m.group(1), re.M))
        name, desc = fm.get("name", ""), fm.get("description", "")
        if not NAME_RE.match(name) or len(name) > 64: errs.append(f"{rel}: bad name '{name}'")
        if name != sk.parent.name: errs.append(f"{rel}: name '{name}' != folder '{sk.parent.name}'")
        if name in names: errs.append(f"{rel}: duplicate name (also {names[name]})")
        names[name] = rel
        if not desc: errs.append(f"{rel}: missing description")
        if len(desc) > 220: errs.append(f"{rel}: description {len(desc)} chars (>220)")
        if not desc.startswith("Use"): errs.append(f"{rel}: description should start with 'Use'")
        n_lines = text.count("\n")
        if n_lines > 150: errs.append(f"{rel}: {n_lines} lines (>150)")
        refdir = sk.parent / "references"
        refs = [p for p in refdir.glob("*") if p.is_file()] if refdir.exists() else []
        if refdir.exists() and not refs: errs.append(f"{rel}: empty references/ dir")
        for ref in set(re.findall(r"(?<![\w/-])references/([\w.-]+\.md)", text)):
            if not (refdir / ref).exists(): errs.append(f"{rel}: missing references/{ref}")
        for f in [sk] + refs:
            if SECRET_RE.search(f.read_text(errors="ignore")): errs.append(f"{f.relative_to(root)}: looks like a secret")
        if group != "common":  # isolation: only own skills and common ones may be named
            body = text + "".join(p.read_text(errors="ignore") for p in refs)
            for other, og in owner.items():
                if og not in (group, "common") and len(other) > 5:
                    if re.search(rf"`{re.escape(other)}`", body):
                        errs.append(f"{rel}: names '{other}' from stack '{og}' (stacks must stand alone)")
        rows.append((group, name, tok(name + desc), tok(text), sum(tok(p.read_text(errors='ignore')) for p in refs)))

per = {}
for g, name, m_, b, r in rows:
    d = per.setdefault(g, [0, 0, 0, 0]); d[0] += 1; d[1] += m_; d[2] += b; d[3] += r
print(f"common/AGENTS.md ~{a} tokens (always on)\n")
print(f"{'stack':16}{'skills':>7}{'idle(meta)':>12}{'bodies':>9}{'refs':>8}")
for p, (n, m_, b, r) in per.items():
    print(f"{p:16}{n:>7}{m_:>12}{b:>9}{r:>8}")
tot = [sum(v[i] for v in per.values()) for i in range(4)]
print(f"{'ALL':16}{tot[0]:>7}{tot[1]:>12}{tot[2]:>9}{tot[3]:>8}")

gen = root / "scripts/gen_docs.py"
if gen.exists():
    r = subprocess.run([sys.executable, str(gen), "--check", str(root)], capture_output=True, text=True)
    if r.returncode != 0:
        errs.append("generated docs are stale: run python3 scripts/gen_docs.py " + r.stdout.strip())

for w in warns: print("WARN:", w)
for e in errs: print("ERROR:", e)
sys.exit(1 if errs else 0)
