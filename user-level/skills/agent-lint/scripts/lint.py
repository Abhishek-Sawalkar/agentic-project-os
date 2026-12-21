#!/usr/bin/env python3
"""agent-lint: mechanical checks of agent files against agent spec v1.

Usage: python lint.py FILE_OR_DIR [FILE_OR_DIR ...] [--peers DIR ...]
  --peers DIR  also load agents in DIR for the uniqueness / overlap checks (not linted).
Exit code 1 if any FAIL. WARN does not fail. Stdlib only.
"""
import re
import sys
from pathlib import Path

REQUIRED = ["name", "description", "tools", "model", "maxTurns", "spec-version"]
SECTIONS = ["Role", "Mission", "Read first", "Inputs", "Outputs",
            "Authority and boundaries", "Procedure", "Done when", "Escalate when", "Log"]
EDIT_TOOLS = {"Edit", "Write", "NotebookEdit"}
MAX_LINES = 120
OVERLAP = 0.6


def parse(text):
    """Return (frontmatter dict, body) or (None, text). Minimal YAML: 'key: value' lines."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            fm = {}
            for ln in lines[1:i]:
                m = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", ln)
                if m:
                    fm[m.group(1)] = m.group(2).strip().strip("\"'")
            return fm, "\n".join(lines[i + 1:])
    return None, text


def collect(paths):
    files = []
    for p in map(Path, paths):
        files += sorted(p.rglob("*.md")) if p.is_dir() else [p]
    return files


def words(s):
    return {w for w in re.findall(r"[a-z]{4,}", s.lower())}


def main(argv):
    peers = []
    if "--peers" in argv:
        k = argv.index("--peers")
        peers, argv = argv[k + 1:], argv[:k]
    targets = collect(argv)
    if not targets:
        print("usage: lint.py FILE_OR_DIR ... [--peers DIR ...]")
        return 2
    loaded = {}
    for f in targets + collect(peers):
        fm, body = parse(f.read_text(encoding="utf-8"))
        loaded[f] = (fm, body)

    fails = 0
    for f in targets:
        fm, body = loaded[f]
        out = []

        def fail(msg): out.append("FAIL " + msg)
        def warn(msg): out.append("WARN " + msg)

        if fm is None:
            fail("no frontmatter (file must start with ---)")
        else:
            for k in REQUIRED:
                if not fm.get(k):
                    fail(f"missing frontmatter field: {k}")
            name = fm.get("name", "")
            if name and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
                fail(f"name '{name}' must be lowercase-hyphens")
            if len(name) > 64:
                fail("name longer than 64 chars")
            for g, (gfm, _) in loaded.items():
                if g != f and gfm and name and gfm.get("name") == name:
                    fail(f"duplicate name '{name}' also in {g}")
            desc = fm.get("description", "")
            if desc and len(desc) > 1024:
                fail("description over 1024 chars")
            dw = words(desc)
            for g, (gfm, _) in loaded.items():
                if g == f or not gfm or not dw:
                    continue
                ow = words(gfm.get("description", ""))
                if ow and len(dw & ow) / len(dw | ow) >= OVERLAP:
                    warn(f"description overlaps '{gfm.get('name')}' ({g.name}); routing key must be distinct")
            tools = [t.strip() for t in fm.get("tools", "").split(",") if t.strip()]
            base = {re.sub(r"\(.*\)", "", t) for t in tools}
            if "*" in base:
                fail("tools: wildcard not allowed, list tools explicitly")
            if "AskUserQuestion" in base and name != "orchestrator":
                fail("only the orchestrator may hold AskUserQuestion")
            if "Agent" in base and name not in ("orchestrator", "manager"):
                fail("only the orchestrator and manager may hold Agent; workers do not start agents")
            if name == "orchestrator" and any(t.startswith("Agent(") for t in tools):
                fail("use plain Agent: a type list here also limits what the Manager can start")
            if "Agent" in base and name == "manager" and not re.search(r"starts only\s*:\**\s*\S", body, re.I):
                fail("manager holds Agent, so it needs a 'Starts only:' line in section 6 naming its workers")
            if base & EDIT_TOOLS and fm.get("isolation") != "worktree":
                if not re.search(r"writes only under\s*:\s*\S", body, re.I):
                    fail("edit-capable agent needs 'isolation: worktree' or a 'Writes only under:' line in section 6")
            if not fm.get("maxTurns", "1").isdigit():
                fail("maxTurns must be an integer")

        heads = re.findall(r"^##\s+(\d+)\.\s+(.+?)\s*$", body, re.M)
        want = [(str(i + 1), s) for i, s in enumerate(SECTIONS)]
        got = [(n, t) for n, t in heads]
        if got != want:
            have = {t for _, t in got}
            miss = [s for s in SECTIONS if s not in have]
            if miss:
                fail("missing sections: " + ", ".join(miss))
            else:
                fail("sections out of order or renumbered; expected: " + " > ".join(SECTIONS))
        n = len(f.read_text(encoding="utf-8").splitlines())
        if n > MAX_LINES:
            warn(f"{n} lines; keep under {MAX_LINES}, move procedure into a skill")

        status = "FAIL" if any(o.startswith("FAIL") for o in out) else "PASS"
        fails += status == "FAIL"
        print(f"{status}  {f}")
        for o in out:
            print("   " + o)
    print(f"\n{len(targets) - fails}/{len(targets)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
