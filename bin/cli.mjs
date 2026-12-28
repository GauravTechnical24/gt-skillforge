#!/usr/bin/env node
/**
 * GT SkillForge (gt-skillforge) Node.js CLI installer.
 * Zero dependencies (Node >=18 built-ins only). Feature parity with scripts/install.py.
 *
 * Examples:
 *   npx github:GauravTechnical24/gt-skillforge --list
 *   npx github:GauravTechnical24/gt-skillforge --detect --target .
 *   npx gt-skillforge --stacks python,fastapi,postgres --tools agents,claude --instructions --target .
 *   npx gt-skillforge --scope global --stacks react,nextjs --tools agents,claude --instructions
 *   npx gt-skillforge --skills nextjs,dev-security --no-common --tools agents
 *   npx gt-skillforge --uninstall --stacks react --tools agents
 */
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const KIT = path.resolve(__dirname, "..");
const HOME = os.homedir();

let VERSION = "2.1.0-dev";
try {
  const pkg = JSON.parse(fs.readFileSync(path.join(KIT, "package.json"), "utf8"));
  if (pkg.version) VERSION = pkg.version;
} catch {
  // fallback to default VERSION
}

// tool -> [project skills dir, user-level skills dir or null when unverified]
const SKILL_DIRS = {
  agents:      [".agents/skills",   path.join(HOME, ".agents/skills")],
  codex:       [".agents/skills",   path.join(HOME, ".agents/skills")],
  claude:      [".claude/skills",   path.join(HOME, ".claude/skills")],
  antigravity: [".agents/skills",   path.join(HOME, ".gemini/config/skills")],
  gemini:      [".gemini/skills",   path.join(HOME, ".gemini/skills")],
  copilot:     [".github/skills",   path.join(HOME, ".copilot/skills")],
  cursor:      [".cursor/skills",   null], // user-level path not verified
  windsurf:    [".windsurf/skills", null], // user-level path not verified
};

const GLOBAL_INSTRUCTIONS = {
  codex: path.join(HOME, ".codex/AGENTS.md"),
  claude: path.join(HOME, ".claude/CLAUDE.md"),
  antigravity: path.join(HOME, ".gemini/AGENTS.md"), // verify against your Antigravity version (~/.gemini/config/)
};

// project marker -> stacks to suggest
const MARKERS = [
  ["pubspec.yaml", ["flutter"]],
  ["build.gradle", ["android", "kotlin"]],
  ["build.gradle.kts", ["android", "kotlin"]],
  ["Package.swift", ["ios"]],
  ["*.xcodeproj", ["ios"]],
  ["tsconfig.json", ["typescript"]],
  ["vite.config.*", ["vite"]],
  ["next.config.*", ["nextjs"]],
  ["pyproject.toml", ["python"]],
  ["requirements.txt", ["python"]],
  ["manage.py", ["django"]],
  ["go.mod", ["go"]],
  ["Cargo.toml", ["rust"]],
  ["pom.xml", ["java"]],
  ["*.csproj", ["dotnet"]],
  ["*.sln", ["dotnet"]],
  ["composer.json", ["php"]],
  ["artisan", ["laravel"]],
  ["supabase/config.toml", ["supabase", "postgres"]],
  ["firebase.json", ["firebase"]],
  ["index.html", ["html-css", "javascript"]],
];

const PKG_DEPS = {
  react: "react",
  "react-native": "react-native",
  expo: "react-native",
  next: "nextjs",
  vite: "vite",
  express: "express",
  typescript: "typescript",
  "@supabase/supabase-js": "supabase",
  firebase: "firebase",
  pg: "postgres",
  mysql2: "mysql",
  "better-sqlite3": "sqlite",
  "@prisma/client": "sql",
  prisma: "sql",
  "drizzle-orm": "sql",
  typeorm: "sql",
  sequelize: "sql",
};

const TEXT_DEPS = {
  fastapi: "fastapi",
  django: "django",
  "spring-boot": "spring-boot",
  "org.springframework.boot": "spring-boot",
  "io.ktor": "kotlin",
  "laravel/framework": "laravel",
  psycopg: "postgres",
  psycopg2: "postgres",
  asyncpg: "postgres",
  pymysql: "mysql",
  mysqlclient: "mysql",
  sqlalchemy: "sql",
  sqlmodel: "sql",
};

const MONO_SKIP = new Set([
  ".git",
  "node_modules",
  "dist",
  "build",
  ".next",
  ".dart_tool",
  "venv",
  ".venv",
  "__pycache__",
]);

const FRONTEND_DEPS = new Set(["react", "next", "vite", "vue", "svelte", "@angular/core"]);

function printHelp() {
  console.log(`GT SkillForge (gt-skillforge) installer — v${VERSION}
Cross-platform Node.js CLI (zero dependencies, Node >=18).

Usage:
  npx gt-skillforge [options]
  npx github:GauravTechnical24/gt-skillforge [options]

Options:
  --scope <project|global>   Install scope (default: project)
  --target <dir>             Project directory for project scope (default: .)
  --stacks <list|all>        Comma-separated stack names, or 'all'
  --skills <list>            Comma-separated individual skill names
  --no-common                Skip common workflow skills
  --tools <list>             Comma-separated tools: ${Object.keys(SKILL_DIRS).join(",")} (default: agents)
  --instructions             Write AGENTS.md (core + chosen stacks) if absent; CLAUDE.md imports it
  --templates                Copy templates to <target>/.ai/templates (project scope)
  --uninstall                Remove selected skill folders
  --dry-run                  Preview actions without changing files
  --list                     List all stacks and skills with token estimates
  --detect                   Inspect --target and suggest stacks
  --auto                     With --detect: install detected stacks automatically
  --version                  Show version and exit
  -h, --help                 Show this help message`);
}

function parseArgs(argv) {
  const opts = {
    scope: "project",
    target: ".",
    stacks: "",
    skills: "",
    noCommon: false,
    tools: "agents",
    instructions: false,
    templates: false,
    uninstall: false,
    dryRun: false,
    list: false,
    detect: false,
    auto: false,
    version: false,
    help: false,
  };

  const valueFlags = new Map([
    ["--scope", "scope"],
    ["--target", "target"],
    ["--stacks", "stacks"],
    ["--skills", "skills"],
    ["--tools", "tools"],
  ]);
  const boolFlags = new Map([
    ["--no-common", "noCommon"],
    ["--instructions", "instructions"],
    ["--templates", "templates"],
    ["--uninstall", "uninstall"],
    ["--dry-run", "dryRun"],
    ["--list", "list"],
    ["--detect", "detect"],
    ["--auto", "auto"],
    ["--version", "version"],
    ["--help", "help"],
    ["-h", "help"],
  ]);

  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (boolFlags.has(arg)) {
      opts[boolFlags.get(arg)] = true;
      continue;
    }
    const eqIdx = arg.indexOf("=");
    if (eqIdx !== -1) {
      const flag = arg.slice(0, eqIdx);
      const val = arg.slice(eqIdx + 1);
      if (valueFlags.has(flag)) {
        opts[valueFlags.get(flag)] = val;
        continue;
      }
    }
    if (valueFlags.has(arg)) {
      if (i + 1 >= argv.length) {
        die(`Missing value for ${arg}`);
      }
      opts[valueFlags.get(arg)] = argv[++i];
      continue;
    }
    die(`Unknown argument: ${arg}. Run with --help for usage.`);
  }

  if (opts.scope !== "project" && opts.scope !== "global") {
    die(`Invalid --scope '${opts.scope}'. Choose 'project' or 'global'.`);
  }
  return opts;
}

function die(msg) {
  console.error(msg);
  process.exit(1);
}

function expandTarget(raw) {
  if (raw === "~") return HOME;
  if (raw.startsWith("~/") || raw.startsWith("~\\")) {
    return path.resolve(HOME, raw.slice(2));
  }
  return path.resolve(raw);
}

function quoteArg(str) {
  if (/^[A-Za-z0-9_./:-]+$/.test(str)) return str;
  if (process.platform === "win32") return `"${str.replace(/"/g, '\\"')}"`;
  return `'${str.replace(/'/g, "'\\''")}'`;
}

function isDir(p) {
  try {
    return fs.statSync(p).isDirectory();
  } catch {
    return false;
  }
}

function exists(p) {
  try {
    fs.lstatSync(p);
    return true;
  } catch {
    return false;
  }
}

function discover() {
  const stacks = {};
  const stacksRoot = path.join(KIT, "stacks");
  for (const name of fs.readdirSync(stacksRoot).sort()) {
    const dir = path.join(stacksRoot, name);
    if (!isDir(dir)) continue;
    const metaPath = path.join(dir, "stack.json");
    const meta = exists(metaPath) ? JSON.parse(fs.readFileSync(metaPath, "utf8")) : {};
    const skillsDir = path.join(dir, "skills");
    const skills = isDir(skillsDir)
      ? fs
          .readdirSync(skillsDir)
          .sort()
          .map((s) => path.join(skillsDir, s))
          .filter((p) => isDir(p) && exists(path.join(p, "SKILL.md")))
      : [];
    stacks[name] = { dir, meta, skills };
  }
  const commonSkillsDir = path.join(KIT, "common", "skills");
  const common = fs
    .readdirSync(commonSkillsDir)
    .sort()
    .map((s) => path.join(commonSkillsDir, s))
    .filter((p) => isDir(p) && exists(path.join(p, "SKILL.md")));
  return { stacks, common };
}

function countCharsRecursive(dir) {
  let total = 0;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      total += countCharsRecursive(full);
    } else if (entry.isFile()) {
      total += fs.readFileSync(full, "utf8").length;
    }
  }
  return total;
}

function tok(dir) {
  return Math.floor(countCharsRecursive(dir) / 4);
}

function metaTokens(skillDir) {
  const t = fs.readFileSync(path.join(skillDir, "SKILL.md"), "utf8");
  const m = t.match(/^name:\s*(.*)$/m);
  const d = t.match(/^description:\s*(.*)$/m);
  return m && d ? Math.floor((m[1].trim().length + d[1].trim().length) / 4) : 40;
}

function matchesMarker(target, pattern) {
  if (pattern.includes("/")) {
    return exists(path.join(target, pattern));
  }
  if (!pattern.includes("*")) {
    return exists(path.join(target, pattern));
  }
  const escaped = pattern.replace(/[.+?^${}()|[\]\\]/g, "\\$&").replace(/\*/g, ".*");
  const re = new RegExp(`^${escaped}$`);
  try {
    return fs.readdirSync(target).some((name) => re.test(name));
  } catch {
    return false;
  }
}

function normalizeDetected(found) {
  if (found.includes("typescript") && found.includes("javascript")) {
    const idx = found.indexOf("javascript");
    if (idx !== -1) found.splice(idx, 1);
  }
  if (found.includes("sql") && ["postgres", "mysql", "sqlite", "supabase"].some((db) => found.includes(db))) {
    const idx = found.indexOf("sql");
    if (idx !== -1) found.splice(idx, 1);
  }
  return found;
}

function detectDir(target, stacks) {
  const found = [];
  const add = (names) => {
    for (const n of names) {
      if (stacks[n] && !found.includes(n)) found.push(n);
    }
  };

  for (const [pattern, names] of MARKERS) {
    if (matchesMarker(target, pattern)) add(names);
  }

  const pj = path.join(target, "package.json");
  if (exists(pj)) {
    try {
      const j = JSON.parse(fs.readFileSync(pj, "utf8"));
      const deps = { ...(j.dependencies || {}), ...(j.devDependencies || {}) };
      const depKeys = Object.keys(deps);
      for (const [dep, st] of Object.entries(PKG_DEPS)) {
        if (dep in deps) add([st]);
      }
      if ("express" in deps || (depKeys.length > 0 && !depKeys.some((x) => FRONTEND_DEPS.has(x)))) {
        add(["node"]);
      }
    } catch {
      // ignore invalid package.json
    }
  }

  for (const f of ["pyproject.toml", "requirements.txt", "pom.xml", "build.gradle", "build.gradle.kts", "composer.json"]) {
    const p = path.join(target, f);
    if (exists(p)) {
      try {
        const text = fs.readFileSync(p, "utf8").toLowerCase();
        for (const [needle, st] of Object.entries(TEXT_DEPS)) {
          if (text.includes(needle)) add([st]);
        }
      } catch {
        // ignore unreadable files
      }
    }
  }

  return normalizeDetected(found);
}

function detect(target, stacks) {
  const found = detectDir(target, stacks);
  const sources = [];
  if (found.length > 0) return { found, sources };

  // Shallow monorepo fallback (depth 1-2: e.g. frontend/, apps/web, packages/api)
  const candidates = [];
  for (const entry of fs.readdirSync(target, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
    if (!entry.isDirectory() || MONO_SKIP.has(entry.name) || entry.name.startsWith(".")) continue;
    const child = path.join(target, entry.name);
    candidates.push(child);
    let subEntries = [];
    try {
      subEntries = fs.readdirSync(child, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name));
    } catch {
      continue;
    }
    for (const sub of subEntries) {
      if (sub.isDirectory() && !MONO_SKIP.has(sub.name) && !sub.name.startsWith(".")) {
        candidates.push(path.join(child, sub.name));
      }
    }
  }

  for (const c of candidates) {
    const subFound = detectDir(c, stacks);
    if (subFound.length > 0) {
      sources.push(path.relative(target, c));
      for (const n of subFound) {
        if (!found.includes(n)) found.push(n);
      }
    }
  }

  return { found: normalizeDetected(found), sources };
}

function copyFiltered(src, dst) {
  fs.cpSync(src, dst, {
    recursive: true,
    force: true,
    filter: (p) => {
      const base = path.basename(p);
      return base !== "__pycache__" && base !== ".DS_Store";
    },
  });
}

function main() {
  const a = parseArgs(process.argv.slice(2));

  if (a.help) {
    printHelp();
    return 0;
  }
  if (a.version) {
    console.log(`gt-skillforge ${VERSION}`);
    return 0;
  }

  const { stacks, common } = discover();

  if (a.list) {
    console.log(`common  (${common.length} workflow skills, added by default)`);
    for (const s of common) {
      console.log(`   ${path.basename(s).padEnd(26)} ~${String(metaTokens(s)).padStart(3)} idle tokens`);
    }
    for (const [n, st] of Object.entries(stacks)) {
      const cat = st.meta.category || "";
      console.log(`\n${n}  [${cat}]  (${st.skills.length} skills)  ${st.meta.title || ""}`);
      for (const s of st.skills) {
        console.log(
          `   ${path.basename(s).padEnd(26)} ~${String(metaTokens(s)).padStart(3)} idle, ~${String(tok(s)).padStart(5)} total tokens`
        );
      }
    }
    return 0;
  }

  const target = expandTarget(a.target);

  if (a.detect) {
    if (!isDir(target)) die(`Target directory does not exist: ${target}`);
    const { found, sources } = detect(target, stacks);
    if (found.length === 0) {
      console.log("No known project files found. Pick stacks by hand: --list");
      return 0;
    }
    if (sources.length > 0) {
      console.log(`Detected stacks (from subfolders ${sources.join(", ")}): ${found.join(", ")}`);
    } else {
      console.log(`Detected stacks: ${found.join(", ")}`);
    }
    console.log(
      `Suggested: npx github:GauravTechnical24/gt-skillforge --stacks ${found.join(",")} --tools agents,claude --instructions --target ${quoteArg(target)}`
    );
    if (!a.auto) return 0;
    a.stacks = found.join(",");
  }

  const want =
    a.stacks.trim() === "all"
      ? Object.keys(stacks)
      : a.stacks
          .split(",")
          .map((x) => x.trim())
          .filter(Boolean);
  const bad = want.filter((s) => !stacks[s]);
  if (bad.length > 0) {
    die(`Unknown stack(s): ${bad.join(", ")}. Available: ${Object.keys(stacks).join(", ")}`);
  }

  const selected = new Map();
  if (!a.noCommon) {
    for (const s of common) selected.set(path.basename(s), s);
  }
  for (const st of want) {
    for (const s of stacks[st].skills) selected.set(path.basename(s), s);
  }

  const allSkills = new Map();
  for (const st of Object.values(stacks)) {
    for (const s of st.skills) allSkills.set(path.basename(s), s);
  }
  for (const s of common) allSkills.set(path.basename(s), s);

  for (const n of a.skills
    .split(",")
    .map((x) => x.trim())
    .filter(Boolean)) {
    if (!allSkills.has(n)) die(`Unknown skill: ${n}`);
    selected.set(n, allSkills.get(n));
  }
  if (selected.size === 0) {
    die("Nothing selected. Use --stacks or --skills (see --list).");
  }

  const tools = a.tools
    .split(",")
    .map((t) => t.trim())
    .filter(Boolean);
  for (const t of tools) {
    if (!SKILL_DIRS[t]) {
      die(`Unknown tool: ${t}. Available: ${Object.keys(SKILL_DIRS).join(", ")}`);
    }
  }
  if (a.scope === "project" && !isDir(target)) {
    die(`Target directory does not exist: ${target}`);
  }

  const dests = [];
  for (const t of tools) {
    const [proj, globDir] = SKILL_DIRS[t];
    let d;
    if (a.scope === "project") {
      d = path.join(target, proj);
    } else if (globDir === null) {
      console.log(`! ${t}: no verified user-level skills path; install per project instead (--scope project).`);
      continue;
    } else {
      d = globDir;
    }
    if (!dests.includes(d)) dests.push(d);
  }

  if (dests.length === 0) {
    console.log("Nothing to do: none of the selected tools have a supported path for this scope.");
    return 1;
  }

  const verb = a.uninstall ? "remove" : "install";
  let removed = 0;
  for (const d of dests) {
    for (const [name, src] of selected.entries()) {
      const out = path.join(d, name);
      if (a.uninstall) {
        if (exists(out)) {
          console.log(`[${verb}] ${out}`);
          removed++;
          if (!a.dryRun) fs.rmSync(out, { recursive: true, force: true });
        }
        continue;
      }
      console.log(`[${verb}] ${name} -> ${d}`);
      if (a.dryRun) continue;
      if (exists(out)) fs.rmSync(out, { recursive: true, force: true });
      copyFiltered(src, out);
    }
    if (a.uninstall && !a.dryRun && isDir(d) && fs.readdirSync(d).length === 0) {
      fs.rmdirSync(d);
    }
  }

  if (a.uninstall) {
    console.log(`Removed ${removed} skill folder(s).`);
    if (a.scope === "project") {
      const kept = ["AGENTS.md", "CLAUDE.md", ".ai/templates"].filter((p) => exists(path.join(target, p)));
      if (kept.length > 0) {
        console.log(`Kept (remove manually if desired): ${kept.join(", ")}`);
      }
    }
  } else {
    let idle = 0;
    for (const src of selected.values()) idle += metaTokens(src);
    console.log(
      `${selected.size} skills x ${dests.length} location(s). Idle cost ~${idle} tokens per tool (names + descriptions only).`
    );
  }

  if (a.instructions && !a.uninstall) {
    let text = fs.readFileSync(path.join(KIT, "common/AGENTS.md"), "utf8");
    let extra = "";
    for (const st of want) {
      const f = path.join(stacks[st].dir, "AGENTS.md");
      if (exists(f)) {
        const body = fs
          .readFileSync(f, "utf8")
          .split(/\r?\n/)
          .filter((l) => !l.startsWith("# "))
          .join("\n")
          .trim();
        extra += `## Stack: ${stacks[st].meta.title || st}\n${body}\n\n`;
      }
    }
    const marker = "## Project specifics";
    if (extra && text.includes(marker)) {
      const idx = text.indexOf(marker);
      text = text.slice(0, idx) + extra + text.slice(idx);
    } else {
      text += `\n${extra}`;
    }

    if (a.scope === "project") {
      const f = path.join(target, "AGENTS.md");
      if (exists(f)) {
        console.log("AGENTS.md exists, not overwritten. Merge by hand from common/AGENTS.md and stacks/<name>/AGENTS.md");
      } else {
        console.log(`[install] ${f} (~${Math.floor(text.length / 4)} tokens)`);
        if (!a.dryRun) fs.writeFileSync(f, text, "utf8");
      }
      if (tools.includes("claude")) {
        const c = path.join(target, "CLAUDE.md");
        if (exists(c)) {
          console.log("CLAUDE.md exists, not changed. Make sure it contains the line: @AGENTS.md");
        } else {
          console.log(`[install] ${c} (imports AGENTS.md)`);
          if (!a.dryRun) fs.writeFileSync(c, "@AGENTS.md\n", "utf8");
        }
      }
    } else {
      for (const t of tools) {
        const f = GLOBAL_INSTRUCTIONS[t];
        if (!f) continue;
        if (exists(f)) {
          console.log(`${f} exists, not overwritten.`);
        } else {
          console.log(`[install] ${f}`);
          if (!a.dryRun) {
            fs.mkdirSync(path.dirname(f), { recursive: true });
            fs.writeFileSync(f, text, "utf8");
          }
        }
      }
      console.log("Global instructions for Cursor/Copilot/Gemini CLI/Windsurf are not written automatically (see docs/tools/).");
    }
  }

  if (a.templates && a.scope === "project" && !a.uninstall) {
    const dst = path.join(target, ".ai", "templates");
    console.log(`[install] templates -> ${dst}`);
    if (!a.dryRun) {
      copyFiltered(path.join(KIT, "common/templates"), dst);
      for (const st of want) {
        const t = path.join(stacks[st].dir, "templates");
        if (isDir(t)) copyFiltered(t, path.join(dst, st));
      }
    }
  }

  console.log("Done. Restart or reopen your agent so it rescans skills.");
  return 0;
}

process.exit(main());
