#!/usr/bin/env python3
"""Flow view: record agent starts and finishes, and redraw .ai/flow/index.html.

Hooks (merged by project-bootstrap): PreToolUse and PostToolUse on Agent|Task, SubagentStart, SubagentStop.
Also run with --render to redraw without an event. Never blocks: always exits 0. Stdlib only.

Parent links: PreToolUse(Agent) carries the caller's agent_id (none = the main session) and the child's
type; the next SubagentStart of that type gets the child's agent_id; PostToolUse with the same
tool_use_id marks it done. run-gates.py adds a GateRed event when it sends an agent back.
"""
import html
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or ".")
DIR = ROOT / ".ai" / "flow"
EVENTS, PAGE = DIR / "events.jsonl", DIR / "index.html"
KEEP = ("hook_event_name", "session_id", "agent_id", "agent_type", "tool_use_id")


def record():
    try:
        d = json.load(sys.stdin)
    except Exception:
        return
    e = {k: d[k] for k in KEEP if d.get(k)}
    ti = d.get("tool_input") or {}
    if ti.get("subagent_type"):
        e["child"] = ti["subagent_type"]
        e["bg"] = bool(ti.get("run_in_background"))
    e["t"] = time.time()
    DIR.mkdir(parents=True, exist_ok=True)
    with open(EVENTS, "a", encoding="utf-8") as f:
        f.write(json.dumps(e) + "\n")


def build(events):
    """Return (root, nodes) for the latest session. Node: dict(name, kids, state, agent)."""
    sid = next((e.get("session_id") for e in reversed(events) if e.get("session_id")), None)
    events = [e for e in events if e.get("session_id") == sid]
    root = {"name": "orchestrator", "kids": [], "state": "running", "agent": None}
    by_call, by_agent, pending, count = {}, {None: root}, {}, {}
    for e in events:
        ev = e.get("hook_event_name")
        if ev == "PreToolUse" and e.get("child"):
            name = e["child"]
            count[name] = count.get(name, 0) + 1
            n = {"name": name, "n": count[name], "kids": [], "state": "starting", "agent": None, "bg": e.get("bg")}
            by_agent.get(e.get("agent_id"), root)["kids"].append(n)
            by_call[e.get("tool_use_id")] = n
            pending.setdefault(name, []).append(n)
        elif ev == "SubagentStart":
            q = pending.get(e.get("agent_type"), [])
            n = q.pop(0) if q else None
            if n is None:  # started without a recorded call: hang it under the root
                n = {"name": e.get("agent_type") or "agent", "n": 1, "kids": [], "state": "running", "agent": None}
                root["kids"].append(n)
            n["agent"], n["state"] = e.get("agent_id"), "running"
            by_agent[e.get("agent_id")] = n
        elif ev == "GateRed" and e.get("agent_id") in by_agent:
            by_agent[e["agent_id"]]["state"] = "sent back"
        elif ev == "SubagentStop" and e.get("agent_id") in by_agent:
            n = by_agent[e["agent_id"]]
            if n.get("bg"):
                n["state"] = "done"
        elif ev == "PostToolUse" and e.get("tool_use_id") in by_call:
            n = by_call[e["tool_use_id"]]
            if not n.get("bg"):
                n["state"] = "done"
    return root


STYLE = {"running": ("#fbe9dc", "#b3430a", "running"), "starting": ("#fbe9dc", "#b3430a", "starting"),
         "sent back": ("#fde2e1", "#b42318", "sent back by a gate"), "done": ("#fffdf8", "#cfc9ba", "done")}


def walk(n, depth=0, out=None):
    out = [] if out is None else out
    out.append((n, depth))
    for k in n["kids"]:
        walk(k, depth + 1, out)
    return out


def box(n):
    bg, bd, label = STYLE.get(n["state"], STYLE["done"])
    title = n["name"] + (f" #{n['n']}" if n.get("n", 1) > 1 else "")
    return (f'<div class="box" style="background:{bg};border-color:{bd}"><b>{html.escape(title)}</b>'
            f'<span style="color:{bd if n["state"] != "done" else "#5d5a52"}">{label}</span></div>')


def tree(n):
    kids = "".join(f"<li>{tree(k)}</li>" for k in n["kids"])
    return box(n) + (f"<ul>{kids}</ul>" if kids else "")


def render():
    events = []
    if EVENTS.exists():
        for line in EVENTS.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                events.append(json.loads(line))
            except Exception:
                pass
    root = build(events)
    nodes = [n for n, _ in walk(root)[1:]]
    live = [n for n, _ in walk(root) if n is not root and n["state"] in ("running", "starting", "sent back")]
    if live:
        now = "Now: " + " > ".join(["orchestrator"] + [n["name"] for n in live])
    elif nodes:
        now = "Now: back with the orchestrator"
    else:
        now = "No agents started yet in this conversation"
    stats = f'{len(nodes)} agent{"" if len(nodes) == 1 else "s"} started · {len(live)} working · {sum(n["state"] == "done" for n in nodes)} done'
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="2">
<title>Agent flow</title><style>
body{{margin:0;background:#f6f3ec;color:#1c1b19;font:15px/1.4 system-ui,sans-serif}}
main{{padding:32px 40px}} h1{{font:400 32px Georgia,serif;margin:0 0 6px}}
.now{{font-weight:600;color:#b3430a;margin:0 0 2px}} .meta{{color:#5d5a52;margin:0 0 28px;font-size:13px}}
.tree,.tree ul{{list-style:none;margin:0;padding:0}} .tree ul{{display:flex;justify-content:center;padding-top:28px;position:relative}}
.tree li{{display:flex;flex-direction:column;align-items:center;position:relative;padding:0 8px}}
.tree ul::before{{content:"";position:absolute;top:0;left:50%;height:14px;border-left:2px solid #8a8378}}
.tree ul>li::before{{content:"";position:absolute;top:-14px;height:14px;left:50%;border-left:2px solid #8a8378}}
.tree ul>li::after{{content:"";position:absolute;top:-14px;left:0;right:0;border-top:2px solid #8a8378}}
.tree ul>li:first-child::after{{left:50%}} .tree ul>li:last-child::after{{right:50%}} .tree ul>li:only-child::after{{display:none}}
.box{{border:2px solid;border-radius:8px;padding:8px 14px;min-width:110px;text-align:center;display:flex;flex-direction:column}}
.box span{{font-size:12px}}
</style></head><body><main><h1>Agent flow</h1><p class="now">{html.escape(now)}</p>
<p class="meta">{stats} · updated {time.strftime('%H:%M:%S')} · refreshes every 2 seconds</p>
<ul class="tree"><li>{tree(root)}</li></ul></main></body></html>"""
    DIR.mkdir(parents=True, exist_ok=True)
    tmp = PAGE.with_suffix(".tmp")
    tmp.write_text(page, encoding="utf-8")
    os.replace(tmp, PAGE)


if __name__ == "__main__":
    try:
        if "--render" not in sys.argv:
            record()
        render()
    except Exception as e:  # never block Claude; show the error instead of a stale page
        try:
            DIR.mkdir(parents=True, exist_ok=True)
            PAGE.write_text(f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="5"><p>Flow view error: {html.escape(repr(e))}</p>', encoding="utf-8")
        except Exception:
            pass
    sys.exit(0)
