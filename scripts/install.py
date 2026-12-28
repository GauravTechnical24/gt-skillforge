#!/usr/bin/env python3
"""GT SkillForge (gt-skillforge) installer. Cross-platform (macOS/Linux/Windows), standard library only.

Each folder in stacks/ is one language or framework and works on its own.
common/ (workflow skills + core AGENTS.md) is added unless you pass --no-common.

Examples:
  python3 scripts/install.py --list
  python3 scripts/install.py --detect --target ~/code/myapp            # suggest stacks for a project
  python3 scripts/install.py --stacks python,fastapi,postgres --tools claude,agents --instructions --target ~/code/api
  python3 scripts/install.py --scope global --stacks react,nextjs --tools agents,claude --instructions
  python3 scripts/install.py --skills nextjs,dev-security --no-common --tools agents
  python3 scripts/install.py --uninstall --stacks react --tools agents
"""
import argparse, json, re, shlex, shutil, signal, sys
from pathlib import Path

VERSION = "2.1.0-dev"
KIT = Path(__file__).resolve().parent.parent
HOME = Path.home()

# tool -> (project skills dir, user-level skills dir or None when unverified)
SKILL_DIRS = {
    "agents":      (".agents/skills",   HOME / ".agents/skills"),      # Codex, Gemini CLI, Copilot, Cursor, Antigravity
    "codex":       (".agents/skills",   HOME / ".agents/skills"),
    "claude":      (".claude/skills",   HOME / ".claude/skills"),
    "antigravity": (".agents/skills",   HOME / ".gemini/config/skills"),
    "gemini":      (".gemini/skills",   HOME / ".gemini/skills"),
    "copilot":     (".github/skills",   HOME / ".copilot/skills"),
    "cursor":      (".cursor/skills",   None),    # user-level path not verified
    "windsurf":    (".windsurf/skills", None),    # user-level path not verified
}
GLOBAL_INSTRUCTIONS = {
    "codex": HOME / ".codex/AGENTS.md",
    "claude": HOME / ".claude/CLAUDE.md",
    "antigravity": HOME / ".gemini/AGENTS.md",  # verify against your Antigravity version (~/.gemini/config/)
}
# project marker -> stacks to suggest
MARKERS = [
    ("pubspec.yaml", ["flutter"]),
    ("build.gradle", ["android", "kotlin"]), ("build.gradle.kts", ["android", "kotlin"]),
    ("Package.swift", ["ios"]), ("*.xcodeproj", ["ios"]),
    ("tsconfig.json", ["typescript"]), ("vite.config.*", ["vite"]), ("next.config.*", ["nextjs"]),
    ("pyproject.toml", ["python"]), ("requirements.txt", ["python"]), ("manage.py", ["django"]),
    ("go.mod", ["go"]), ("Cargo.toml", ["rust"]), ("pom.xml", ["java"]),
    ("*.csproj", ["dotnet"]), ("*.sln", ["dotnet"]), ("composer.json", ["php"]), ("artisan", ["laravel"]),
    ("supabase/config.toml", ["supabase", "postgres"]), ("firebase.json", ["firebase"]),
    ("index.html", ["html-css", "javascript"]),
]
PKG_DEPS = {"react": "react", "react-native": "react-native", "expo": "react-native", "next": "nextjs",
            "vite": "vite", "express": "express", "typescript": "typescript",
            "@supabase/supabase-js": "supabase", "firebase": "firebase", "pg": "postgres",
            "mysql2": "mysql", "better-sqlite3": "sqlite",
            "@prisma/client": "sql", "prisma": "sql", "drizzle-orm": "sql", "typeorm": "sql", "sequelize": "sql"}
TEXT_DEPS = {"fastapi": "fastapi", "django": "django", "spring-boot": "spring-boot",
             "org.springframework.boot": "spring-boot", "io.ktor": "kotlin", "laravel/framework": "laravel",
             "psycopg": "postgres", "psycopg2": "postgres", "asyncpg": "postgres",
             "pymysql": "mysql", "mysqlclient": "mysql", "sqlalchemy": "sql", "sqlmodel": "sql"}
MONO_SKIP = {".git", "node_modules", "dist", "build", ".next", ".dart_tool", "venv", ".venv", "__pycache__"}
FRONTEND_DEPS = {"react", "next", "vite", "vue", "svelte", "@angular/core"}


def discover():
    stacks = {}
    for d in sorted((KIT / "stacks").iterdir()):
        if not d.is_dir():
            continue
        meta = json.loads((d / "stack.json").read_text()) if (d / "stack.json").exists() else {}
        skills = sorted(s for s in (d / "skills").iterdir() if s.is_dir() and (s / "SKILL.md").exists())
        stacks[d.name] = {"dir": d, "meta": meta, "skills": skills}
    common = sorted(s for s in (KIT / "common/skills").iterdir() if s.is_dir() and (s / "SKILL.md").exists())
    return stacks, common


def tok(p: Path) -> int:
    return sum(len(f.read_text(errors="ignore")) for f in p.rglob("*") if f.is_file()) // 4


def meta_tokens(skill: Path) -> int:
    t = (skill / "SKILL.md").read_text()
    m = re.search(r"^name:\s*(.*)$", t, re.M)
    d = re.search(r"^description:\s*(.*)$", t, re.M)
    return (len(m.group(1)) + len(d.group(1))) // 4 if m and d else 40


def _detect_dir(target: Path, stacks):
    found = []

    def add(names):
        for n in names:
            if n in stacks and n not in found:
                found.append(n)

    for pattern, names in MARKERS:
        if any(target.glob(pattern)):
            add(names)
    pj = target / "package.json"
    if pj.exists():
        try:
            j = json.loads(pj.read_text())
            deps = {**j.get("dependencies", {}), **j.get("devDependencies", {})}
            for dep, st in PKG_DEPS.items():
                if dep in deps:
                    add([st])
            if "express" in deps or (deps and not any(x in deps for x in FRONTEND_DEPS)):
                add(["node"])
        except Exception:
            pass
    for f in ["pyproject.toml", "requirements.txt", "pom.xml", "build.gradle", "build.gradle.kts", "composer.json"]:
        p = target / f
        if p.exists():
            text = p.read_text(errors="ignore").lower()
            for needle, st in TEXT_DEPS.items():
                if needle in text:
                    add([st])
    # Drop redundant javascript suggestion when TypeScript is detected
    if "typescript" in found and "javascript" in found:
        found.remove("javascript")
    # Drop generic sql when a specific SQL engine is already detected
    if "sql" in found and any(db in found for db in ("postgres", "mysql", "sqlite", "supabase")):
        found.remove("sql")
    return found


def detect(target: Path, stacks):
    found = _detect_dir(target, stacks)
    sources = []
    if found:
        return found, sources
    # Shallow monorepo fallback (depth 1-2: e.g. frontend/, apps/web, packages/api)
    candidates = []
    for child in sorted(target.iterdir()):
        if not child.is_dir() or child.name in MONO_SKIP or child.name.startswith("."):
            continue
        candidates.append(child)
        for sub in sorted(child.iterdir()):
            if sub.is_dir() and sub.name not in MONO_SKIP and not sub.name.startswith("."):
                candidates.append(sub)
    for c in candidates:
        sub_found = _detect_dir(c, stacks)
        if sub_found:
            sources.append(str(c.relative_to(target)))
            for n in sub_found:
                if n not in found:
                    found.append(n)
    if "typescript" in found and "javascript" in found:
        found.remove("javascript")
    if "sql" in found and any(db in found for db in ("postgres", "mysql", "sqlite", "supabase")):
        found.remove("sql")
    return found, sources


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scope", choices=["project", "global"], default="project")
    ap.add_argument("--target", default=".", help="project directory (project scope)")
    ap.add_argument("--stacks", default="", help="comma list of stack folders, or 'all'")
    ap.add_argument("--skills", default="", help="comma list of individual skill names")
    ap.add_argument("--no-common", action="store_true", help="do not add the workflow skills from common/")
    ap.add_argument("--tools", default="agents", help="comma list: " + ",".join(SKILL_DIRS))
    ap.add_argument("--instructions", action="store_true", help="write AGENTS.md (core + chosen stacks) if absent; CLAUDE.md imports it")
    ap.add_argument("--templates", action="store_true", help="copy templates to <target>/.ai/templates (project scope)")
    ap.add_argument("--uninstall", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--detect", action="store_true", help="look at --target and suggest stacks")
    ap.add_argument("--auto", action="store_true", help="with --detect: install the detected stacks")
    ap.add_argument("--version", action="version", version=f"gt-skillforge {VERSION}")
    a = ap.parse_args()

    stacks, common = discover()
    if a.list:
        print(f"common  ({len(common)} workflow skills, added by default)")
        for s in common:
            print(f"   {s.name:26} ~{meta_tokens(s):>3} idle tokens")
        for n, st in stacks.items():
            cat = st["meta"].get("category", "")
            print(f"\n{n}  [{cat}]  ({len(st['skills'])} skills)  {st['meta'].get('title', '')}")
            for s in st["skills"]:
                print(f"   {s.name:26} ~{meta_tokens(s):>3} idle, ~{tok(s):>5} total tokens")
        return 0

    target = Path(a.target).expanduser().resolve()
    if a.detect:
        if not target.is_dir():
            sys.exit(f"Target directory does not exist: {target}")
        found, sources = detect(target, stacks)
        if not found:
            print("No known project files found. Pick stacks by hand: --list")
            return 0
        if sources:
            print(f"Detected stacks (from subfolders {', '.join(sources)}):", ", ".join(found))
        else:
            print("Detected stacks:", ", ".join(found))
        print(f"Suggested: python3 scripts/install.py --stacks {','.join(found)} --tools agents,claude --instructions --target {shlex.quote(str(target))}")
        if not a.auto:
            return 0
        a.stacks = ",".join(found)

    want = list(stacks) if a.stacks.strip() == "all" else [x.strip() for x in a.stacks.split(",") if x.strip()]
    bad = [s for s in want if s not in stacks]
    if bad:
        sys.exit(f"Unknown stack(s): {', '.join(bad)}. Available: {', '.join(stacks)}")
    selected = {}
    if not a.no_common:
        for s in common:
            selected[s.name] = s
    for st in want:
        for s in stacks[st]["skills"]:
            selected[s.name] = s
    allskills = {s.name: s for st in stacks.values() for s in st["skills"]}
    allskills.update({s.name: s for s in common})
    for n in [x.strip() for x in a.skills.split(",") if x.strip()]:
        if n not in allskills:
            sys.exit(f"Unknown skill: {n}")
        selected[n] = allskills[n]
    if not selected:
        sys.exit("Nothing selected. Use --stacks or --skills (see --list).")

    tools = [t.strip() for t in a.tools.split(",") if t.strip()]
    for t in tools:
        if t not in SKILL_DIRS:
            sys.exit(f"Unknown tool: {t}. Available: {', '.join(SKILL_DIRS)}")
    if a.scope == "project" and not target.is_dir():
        sys.exit(f"Target directory does not exist: {target}")

    dests = []
    for t in tools:
        proj, glob_ = SKILL_DIRS[t]
        if a.scope == "project":
            d = target / proj
        elif glob_ is None:
            print(f"! {t}: no verified user-level skills path; install per project instead (--scope project).")
            continue
        else:
            d = glob_
        if d not in dests:
            dests.append(d)

    if not dests:
        print("Nothing to do: none of the selected tools have a supported path for this scope.")
        return 1

    verb = "remove" if a.uninstall else "install"
    removed = 0
    for d in dests:
        for name, src in selected.items():
            out = d / name
            if a.uninstall:
                if out.exists():
                    print(f"[{verb}] {out}")
                    removed += 1
                    if not a.dry_run:
                        shutil.rmtree(out)
                continue
            print(f"[{verb}] {name} -> {d}")
            if a.dry_run:
                continue
            if out.exists():
                shutil.rmtree(out)
            shutil.copytree(src, out, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
        if a.uninstall and not a.dry_run and d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    if a.uninstall:
        print(f"Removed {removed} skill folder(s).")
        if a.scope == "project":
            kept = [p for p in ("AGENTS.md", "CLAUDE.md", ".ai/templates") if (target / p).exists()]
            if kept:
                print(f"Kept (remove manually if desired): {', '.join(kept)}")
    else:
        idle = sum(meta_tokens(s) for s in selected.values())
        print(f"{len(selected)} skills x {len(dests)} location(s). Idle cost ~{idle} tokens per tool (names + descriptions only).")

    if a.instructions and not a.uninstall:
        text = (KIT / "common/AGENTS.md").read_text()
        extra = ""
        for st in want:
            f = stacks[st]["dir"] / "AGENTS.md"
            if f.exists():
                body = "\n".join(l for l in f.read_text().splitlines() if not l.startswith("# "))
                extra += f"## Stack: {stacks[st]['meta'].get('title', st)}\n{body.strip()}\n\n"
        marker = "## Project specifics"
        if extra and marker in text:
            head, tail = text.split(marker, 1)
            text = head + extra + marker + tail
        else:
            text += "\n" + extra
        if a.scope == "project":
            f = target / "AGENTS.md"
            if f.exists():
                print("AGENTS.md exists, not overwritten. Merge by hand from common/AGENTS.md and stacks/<name>/AGENTS.md")
            else:
                print(f"[install] {f} (~{len(text)//4} tokens)")
                if not a.dry_run:
                    f.write_text(text)
            if "claude" in tools:
                c = target / "CLAUDE.md"
                if c.exists():
                    print("CLAUDE.md exists, not changed. Make sure it contains the line: @AGENTS.md")
                else:
                    print(f"[install] {c} (imports AGENTS.md)")
                    if not a.dry_run:
                        c.write_text("@AGENTS.md\n")
        else:
            for t in tools:
                f = GLOBAL_INSTRUCTIONS.get(t)
                if not f:
                    continue
                if f.exists():
                    print(f"{f} exists, not overwritten.")
                else:
                    print(f"[install] {f}")
                    if not a.dry_run:
                        f.parent.mkdir(parents=True, exist_ok=True)
                        f.write_text(text)
            print("Global instructions for Cursor/Copilot/Gemini CLI/Windsurf are not written automatically (see docs/tools/).")

    if a.templates and a.scope == "project" and not a.uninstall:
        dst = target / ".ai" / "templates"
        print(f"[install] templates -> {dst}")
        if not a.dry_run:
            shutil.copytree(KIT / "common/templates", dst, dirs_exist_ok=True)
            for st in want:
                t = stacks[st]["dir"] / "templates"
                if t.is_dir():
                    shutil.copytree(t, dst / st, dirs_exist_ok=True)

    print("Done. Restart or reopen your agent so it rescans skills.")
    return 0


if __name__ == "__main__":
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
