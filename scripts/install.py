#!/usr/bin/env python3
"""dev-skills-kit installer. Cross-platform (macOS/Linux/Windows), standard library only.

Examples:
  python3 scripts/install.py --list
  python3 scripts/install.py --packs core,react,database --tools agents,claude --instructions --target ~/code/myapp
  python3 scripts/install.py --scope global --packs all --tools agents,claude,antigravity,codex --instructions
  python3 scripts/install.py --skills nextjs,react-core,dev-security --tools agents
  python3 scripts/install.py --uninstall --packs react --tools agents
"""
import argparse, shutil, signal, sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
HOME = Path.home()

# tool -> (project path, global path or None if unverified)
SKILL_DIRS = {
    "agents":      (".agents/skills",  HOME / ".agents/skills"),     # Codex, Gemini CLI, Copilot, Cursor(project), Antigravity(project)
    "codex":       (".agents/skills",  HOME / ".agents/skills"),
    "claude":      (".claude/skills",  HOME / ".claude/skills"),
    "antigravity": (".agents/skills",  HOME / ".gemini/config/skills"),
    "gemini":      (".gemini/skills",  HOME / ".gemini/skills"),
    "copilot":     (".github/skills",  HOME / ".copilot/skills"),
    "cursor":      (".cursor/skills",  None),   # user-level path not verified
    "windsurf":    (".windsurf/skills", None),  # official docs page not fetched; user-level path not verified
}
GLOBAL_INSTRUCTIONS = {  # tool -> file (written only if absent)
    "codex": HOME / ".codex/AGENTS.md",
    "claude": HOME / ".claude/CLAUDE.md",
    "antigravity": HOME / ".gemini/AGENTS.md",
}


def discover():
    packs = {}
    for pdir in sorted((KIT / "packs").iterdir()):
        if pdir.is_dir():
            packs[pdir.name] = sorted(s for s in (pdir / "skills").iterdir() if (s / "SKILL.md").exists())
    return packs


def tok(p: Path) -> int:
    return sum(len(f.read_text(errors="ignore")) for f in p.rglob("*") if f.is_file()) // 4


def meta(skill: Path) -> int:
    import re
    m = re.search(r"^name:\s*(.*)$", (skill / "SKILL.md").read_text(), re.M)
    d = re.search(r"^description:\s*(.*)$", (skill / "SKILL.md").read_text(), re.M)
    return (len(m.group(1)) + len(d.group(1))) // 4 if m and d else 40


def say(msg):
    print(msg)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scope", choices=["project", "global"], default="project")
    ap.add_argument("--target", default=".", help="project directory (project scope)")
    ap.add_argument("--packs", default="core", help="comma list or 'all'")
    ap.add_argument("--skills", default="", help="comma list of individual skill names (adds to --packs; use --packs '' for only these)")
    ap.add_argument("--tools", default="agents", help="comma list: " + ",".join(SKILL_DIRS))
    ap.add_argument("--instructions", action="store_true", help="also install AGENTS.md (and CLAUDE.md import / global files) if absent")
    ap.add_argument("--templates", action="store_true", help="copy templates/ to <target>/.ai/templates (project scope)")
    ap.add_argument("--uninstall", action="store_true", help="remove the selected skills from the selected tool folders")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list", action="store_true", help="list packs and skills")
    a = ap.parse_args()

    packs = discover()
    if a.list:
        for p, skills in packs.items():
            say(f"{p}  ({len(skills)} skills)")
            for s in skills:
                say(f"   {s.name:24} ~{tok(s):>5} tokens in total, ~{meta(s):>3} always loaded")
        return 0

    want = list(packs) if a.packs.strip() == "all" else [x for x in a.packs.split(",") if x.strip()]
    bad = [p for p in want if p not in packs]
    if bad:
        sys.exit(f"Unknown pack(s): {', '.join(bad)}. Available: {', '.join(packs)}")
    selected = {}
    for p in want:
        for s in packs[p]:
            selected[s.name] = s
    allskills = {s.name: s for ss in packs.values() for s in ss}
    for n in [x for x in a.skills.split(",") if x.strip()]:
        if n not in allskills:
            sys.exit(f"Unknown skill: {n}")
        selected[n] = allskills[n]
    if not selected:
        sys.exit("Nothing selected. Use --packs or --skills.")

    tools = [t for t in a.tools.split(",") if t.strip()]
    for t in tools:
        if t not in SKILL_DIRS:
            sys.exit(f"Unknown tool: {t}. Available: {', '.join(SKILL_DIRS)}")

    target = Path(a.target).expanduser().resolve()
    if a.scope == "project" and not target.is_dir():
        sys.exit(f"Target directory does not exist: {target}")

    dests = []
    for t in tools:
        proj, glob_ = SKILL_DIRS[t]
        if a.scope == "project":
            d = target / proj
        elif glob_ is None:
            say(f"! {t}: no verified user-level skills path; install per project instead (--scope project).")
            continue
        else:
            d = glob_
        if d not in dests:
            dests.append(d)

    verb = "remove" if a.uninstall else "install"
    for d in dests:
        for name, src in selected.items():
            out = d / name
            if a.uninstall:
                if out.exists():
                    say(f"[{verb}] {out}")
                    if not a.dry_run:
                        shutil.rmtree(out)
                continue
            say(f"[{verb}] {name} -> {d}")
            if a.dry_run:
                continue
            if out.exists():
                shutil.rmtree(out)
            shutil.copytree(src, out, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
    if not a.uninstall:
        say(f"{len(selected)} skills x {len(dests)} location(s). Estimated idle cost: ~{sum(meta(s) for s in selected.values())} tokens per tool (names + descriptions only).")

    if a.instructions and not a.uninstall:
        core = (KIT / "AGENTS.md").read_text()
        if a.scope == "project":
            f = target / "AGENTS.md"
            if f.exists():
                say(f"AGENTS.md exists, not overwritten. Merge manually from {KIT / 'AGENTS.md'}")
            else:
                say(f"[install] {f}")
                if not a.dry_run:
                    f.write_text(core)
            if "claude" in tools:
                c = target / "CLAUDE.md"
                if c.exists():
                    say("CLAUDE.md exists, not changed. Ensure it contains the line: @AGENTS.md")
                else:
                    say(f"[install] {c} (imports AGENTS.md)")
                    if not a.dry_run:
                        c.write_text("@AGENTS.md\n")
        else:
            for t in tools:
                f = GLOBAL_INSTRUCTIONS.get(t)
                if not f:
                    continue
                if f.exists():
                    say(f"{f} exists, not overwritten.")
                else:
                    say(f"[install] {f}")
                    if not a.dry_run:
                        f.parent.mkdir(parents=True, exist_ok=True)
                        f.write_text(core)
            say("Global instructions for Cursor/Copilot/Gemini CLI/Windsurf are not written automatically (use each tool's settings; see docs/tools/).")

    if a.templates and a.scope == "project" and not a.uninstall:
        dst = target / ".ai" / "templates"
        say(f"[install] templates -> {dst}")
        if not a.dry_run:
            shutil.copytree(KIT / "templates", dst, dirs_exist_ok=True)

    say("Done. Restart or reopen your agent so it rescans skills.")
    return 0


if __name__ == "__main__":
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
