#!/usr/bin/env python3
"""Validate skills and report token budgets. Exit 1 on errors. Usage: python3 scripts/validate.py [repo_root]"""
import re, sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
tok = lambda s: len(s) // 4
errs, warns = [], []
names = {}
rows = []
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SECRET_RE = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")

agents = root / "AGENTS.md"
a = tok(agents.read_text()) if agents.exists() else 0
if a > 900:
    errs.append(f"AGENTS.md is ~{a} tokens (>900)")

for sk in sorted((root / "packs").glob("*/skills/*/SKILL.md")):
    pack = sk.parts[-4]
    text = sk.read_text()
    rel = sk.relative_to(root)
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        errs.append(f"{rel}: frontmatter must start at line 1"); continue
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
    rows.append((pack, name, tok(name + desc), tok(text), sum(tok(p.read_text(errors='ignore')) for p in refs)))

per = {}
for pack, name, m_, b, r in rows:
    d = per.setdefault(pack, [0, 0, 0, 0]); d[0] += 1; d[1] += m_; d[2] += b; d[3] += r
print(f"AGENTS.md ~{a} tokens (always on)\n")
print(f"{'pack':14}{'skills':>7}{'idle(meta)':>12}{'bodies':>9}{'refs':>8}")
for p, (n, m_, b, r) in per.items():
    print(f"{p:14}{n:>7}{m_:>12}{b:>9}{r:>8}")
tot = [sum(v[i] for v in per.values()) for i in range(4)]
print(f"{'ALL':14}{tot[0]:>7}{tot[1]:>12}{tot[2]:>9}{tot[3]:>8}")
print(f"\nInstall everything: idle ~{a + tot[1]} tokens. Typical stack (core+react+database): see README. A task loads one body (~{tot[2] // max(tot[0],1)} avg).")
for w in warns: print("WARN:", w)
for e in errs: print("ERROR:", e)
sys.exit(1 if errs else 0)
