#!/usr/bin/env python3
"""
hub.py - turns a vibe-to-fde analysis JSON (plus optional gaps, progress,
resources and portfolio files) into one self-contained HTML "learning hub":
a small classroom built from the learner's own build, with an overview, a
component map, a guided lesson tour, a gaps walkthrough, a portfolio viewer
and a glossary.

Usage:
    python3 hub.py <root>/.fde/analysis/<id>.json -o <root>/docs/<id>/index.html
    python3 hub.py <root>/.fde/analysis/<id>.json -o <root>/docs/<id>/index.html \\
        --gaps <root>/.fde/analysis/<id>.gaps.json \\
        --progress <root>/.fde/progress.json \\
        --resources skills/learning-resources/resources.yaml \\
        --portfolio-dir <root>/docs/portfolio

Standard library only: argparse, html, json, re, sys, webbrowser, pathlib.
No third-party packages, no CDN scripts or fonts. The output HTML works
fully offline, opened directly from file://.

Reuses generate.py's validation, layout engine, SVG drawing, palette and
resources.yaml loader rather than duplicating them; see the import below.
Nothing here is imported by generate.py, so generate.py's own behavior is
unchanged.
"""

import argparse
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate  # noqa: E402  (reuse layout engine, palette, SVG, resources loader, validate)

esc = generate.esc

REQUIRED_GAPS_KEYS = ["build_id", "generated_at", "gaps"]
REQUIRED_GAP_KEYS = ["gap_id", "title", "severity", "status"]

PHASE_LABELS = ["Intake", "Breakdown", "Gaps", "Portfolio", "Project 1", "Project 2", "Project 3"]
PORTFOLIO_FILES = ["README.md", "ARCHITECTURE.md", "DECISIONS.md", "EVALS.md", "DEMO.md"]


def fail(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


# ---------------------------------------------------------------------------
# Gaps JSON loading + validation
# ---------------------------------------------------------------------------

def load_gaps(path: str) -> dict:
    gaps_path = Path(path)
    if not gaps_path.exists():
        fail(f"gaps file not found: {gaps_path}")
    try:
        data = json.loads(gaps_path.read_text())
    except json.JSONDecodeError as exc:
        fail(f"{gaps_path} is not valid JSON: {exc}")
    missing = [k for k in REQUIRED_GAPS_KEYS if k not in data]
    if missing:
        fail(f"gaps JSON is missing required top-level key(s): {', '.join(missing)}")
    if not isinstance(data.get("gaps"), list):
        fail("gaps JSON 'gaps' must be an array")
    for i, g in enumerate(data["gaps"]):
        missing = [k for k in REQUIRED_GAP_KEYS if k not in g]
        if missing:
            fail(f"gaps[{i}] is missing required key(s): {', '.join(missing)}")
    return data


def attach_resources_resolved_list(items: list, resources_by_id: dict) -> None:
    """Same idea as generate.attach_resources_resolved, but for any list of
    dicts that carry a 'resources' field of resource ids (components or
    gaps)."""
    for item in items:
        ids = item.get("resources") or []
        resolved = []
        for rid in ids:
            r = resources_by_id.get(rid)
            if r:
                resolved.append({"title": r.get("title", rid), "url": r.get("url", ""), "why": r.get("why", "")})
        if resolved:
            item["resources_resolved"] = resolved


# ---------------------------------------------------------------------------
# Lesson fallbacks: degrade gracefully when the teaching-agent hasn't filled
# a field in yet, per the task brief.
# ---------------------------------------------------------------------------

def resolved_component_lesson(c: dict) -> dict:
    lesson = c.get("lesson") or {}
    return {
        "where": lesson.get("where") or "",
        "snippet_path": lesson.get("snippet_path") or (c.get("evidence") or [""])[0],
        "snippet": lesson.get("snippet") or "",
        "plain_words": lesson.get("plain_words") or c.get("eli5") or "",
        "field_term": lesson.get("field_term") or c.get("pattern") or c.get("kind") or c.get("name", ""),
        "field_definition": lesson.get("field_definition") or c.get("field_definition") or "",
        "why_fde_cares": lesson.get("why_fde_cares") or c.get("why_fde_cares") or "",
        "bridge": lesson.get("bridge") or "",
        "check_question": lesson.get("check_question") or "",
        "check_answer": lesson.get("check_answer") or "",
    }


def resolved_gap_lesson(g: dict) -> dict:
    # The teaching fields may arrive nested under a "lesson" object (mirroring
    # a component's shape) or flat on the gap itself; accept either so this
    # degrades gracefully regardless of which shape a given build uses.
    lesson = g.get("lesson") or {}

    def pick(*keys):
        for k in keys:
            v = lesson.get(k)
            if v:
                return v
            v = g.get(k)
            if v:
                return v
        return ""

    return {
        "where": pick("where"),
        "snippet_path": pick("snippet_path") or (g.get("evidence") or [""])[0],
        "snippet": pick("snippet"),
        "plain_words": pick("plain_words", "eli5"),
        "field_term": pick("field_term"),
        "field_definition": pick("field_definition") or g.get("field_definition") or "",
        "why_it_matters_here": pick("why_it_matters_here") or g.get("why_it_matters_here") or "",
        "smallest_fix": pick("smallest_fix") or g.get("smallest_fix") or "",
        "how_to_measure": pick("how_to_measure") or g.get("how_to_measure") or "",
        "check_question": pick("check_question"),
        "check_answer": pick("check_answer"),
    }


# ---------------------------------------------------------------------------
# Terms (glossary): every field_term used on the page, alphabetical.
# ---------------------------------------------------------------------------

def build_terms(components: list, gaps_list: list) -> list:
    terms = {}
    for c in components:
        lesson = c.get("_lesson_resolved", {})
        term = (lesson.get("field_term") or "").strip()
        definition = (lesson.get("field_definition") or "").strip()
        if term and term.lower() not in terms:
            terms[term.lower()] = {"term": term, "definition": definition}
    for g in gaps_list:
        lesson = g.get("_lesson_resolved", {})
        term = (lesson.get("field_term") or "").strip()
        definition = (lesson.get("field_definition") or "").strip()
        if term and term.lower() not in terms:
            terms[term.lower()] = {"term": term, "definition": definition}
    return sorted(terms.values(), key=lambda t: t["term"].lower())


# ---------------------------------------------------------------------------
# Progress: the phase strip across the top of the page.
# ---------------------------------------------------------------------------

def project_status(entry) -> str:
    if isinstance(entry, dict):
        return entry.get("status", "not-started")
    if isinstance(entry, str):
        return entry
    return "not-started"


def build_phase_strip(progress: dict, build_id: str, build_root: str) -> list:
    """Returns a list of {label, status} for the top phase strip.
    status is one of not-started / in-progress / complete."""
    if progress is None:
        return [{"label": lbl, "status": "unknown"} for lbl in PHASE_LABELS]

    build_entry = None
    for b in progress.get("builds", []):
        if b.get("id") == build_id or b.get("root") == build_root:
            build_entry = b
            break

    intake_status = "complete" if progress.get("learner") or progress.get("builds") else "not-started"
    phases = (build_entry or {}).get("phases", {})
    breakdown_status = phases.get("analyze", "not-started")
    gaps_status = phases.get("gaps", "not-started")
    portfolio_status = phases.get("portfolio", "not-started")

    projects = progress.get("projects", {})
    p1 = project_status(projects.get("system-design"))
    p2 = project_status(projects.get("hybrid-rag"))
    p3 = project_status(projects.get("capstone"))

    statuses = [intake_status, breakdown_status, gaps_status, portfolio_status, p1, p2, p3]
    return [{"label": lbl, "status": st} for lbl, st in zip(PHASE_LABELS, statuses)]


# ---------------------------------------------------------------------------
# Minimal markdown -> HTML converter for the Portfolio tab. Small and safe:
# escapes everything and only ever emits a fixed whitelist of tags. Handles
# headings, paragraphs, unordered/ordered lists, fenced code blocks, bold
# text and links.
# ---------------------------------------------------------------------------

def inline_md(s: str) -> str:
    out = []
    pos = 0
    pattern = re.compile(r"\*\*(.+?)\*\*|\[([^\]]+)\]\(([^)\s]+)\)")
    for m in pattern.finditer(s):
        out.append(esc(s[pos:m.start()]))
        if m.group(1) is not None:
            out.append(f"<strong>{esc(m.group(1))}</strong>")
        else:
            out.append(f'<a href="{esc(m.group(3))}" target="_blank" rel="noopener">{esc(m.group(2))}</a>')
        pos = m.end()
    out.append(esc(s[pos:]))
    return "".join(out)


def markdown_to_html(text: str) -> str:
    lines = text.splitlines()
    out = []
    i = 0
    n = len(lines)
    heading_re = re.compile(r"^(#{1,6})\s+(.*)$")
    ul_re = re.compile(r"^\s*[-*]\s+(.*)$")
    ol_re = re.compile(r"^\s*\d+\.\s+(.*)$")
    block_start_re = re.compile(r"^(#{1,6})\s+|^\s*[-*]\s+|^\s*\d+\.\s+|^\s*```")

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1  # skip closing fence, if present
            out.append(f"<pre><code>{esc(chr(10).join(buf))}</code></pre>")
            continue

        m = heading_re.match(line)
        if m:
            level = len(m.group(1))
            out.append(f"<h{level}>{inline_md(m.group(2))}</h{level}>")
            i += 1
            continue

        m = ul_re.match(line)
        if m:
            items = []
            while i < n and ul_re.match(lines[i]):
                items.append(ul_re.match(lines[i]).group(1))
                i += 1
            out.append("<ul>" + "".join(f"<li>{inline_md(it)}</li>" for it in items) + "</ul>")
            continue

        m = ol_re.match(line)
        if m:
            items = []
            while i < n and ol_re.match(lines[i]):
                items.append(ol_re.match(lines[i]).group(1))
                i += 1
            out.append("<ol>" + "".join(f"<li>{inline_md(it)}</li>" for it in items) + "</ol>")
            continue

        if stripped == "":
            i += 1
            continue

        buf = [line]
        i += 1
        while i < n and lines[i].strip() != "" and not block_start_re.match(lines[i]):
            buf.append(lines[i])
            i += 1
        out.append(f"<p>{inline_md(' '.join(b.strip() for b in buf))}</p>")

    return "\n".join(out)


def load_portfolio(portfolio_dir: str) -> list:
    base = Path(portfolio_dir)
    files = []
    for name in PORTFOLIO_FILES:
        p = base / name
        if p.exists():
            try:
                text = p.read_text()
            except Exception:
                continue
            files.append({"name": name, "html": markdown_to_html(text)})
    return files


# ---------------------------------------------------------------------------
# CSS + JS
# ---------------------------------------------------------------------------

BASE_CSS = """
:root{
  --bg:#f7f8fa; --panel-bg:#ffffff; --text:#1c2430; --muted:#5a6472;
  --border:#d7dce2; --accent:#3b5570; --accent-strong:#274056; --header-bg:#eef1f5;
  --edge-stroke:#8a94a3; --edge-text:#5a6472; --link:#1f5aa8;
  --code-bg:#eef1f5; --badge-yes-bg:#c2681d; --badge-no-bg:#3b5570;
  --card-bg:#ffffff; --pill-bg:#eef1f5; --pill-text:#3a424c;
  --sev-high:#a8471f; --sev-medium:#c2681d; --sev-low:#5a6472; --sev-critical:#7a1f1f;
  --status-complete:#2f7a4f; --status-progress:#c2681d; --status-none:#8a94a3;
  --focus:#1f5aa8;
}
@media (prefers-color-scheme: dark){
  :root{
    --bg:#14181d; --panel-bg:#1c2229; --text:#e7ecf1; --muted:#9aa5b1;
    --border:#333c46; --accent:#7fa8cc; --accent-strong:#a9cdec; --header-bg:#1a2027;
    --edge-stroke:#6b7684; --edge-text:#9aa5b1; --link:#7fb0ff;
    --code-bg:#12161a; --badge-yes-bg:#e08a3d; --badge-no-bg:#5a6472;
    --card-bg:#1c2229; --pill-bg:#242c34; --pill-text:#c8d0d9;
    --sev-high:#e08a3d; --sev-medium:#e0a23d; --sev-low:#9aa5b1; --sev-critical:#e0603d;
    --status-complete:#4fae74; --status-progress:#e0a23d; --status-none:#5a6472;
    --focus:#7fb0ff;
  }
}
:root[data-theme="light"]{
  --bg:#f7f8fa; --panel-bg:#ffffff; --text:#1c2430; --muted:#5a6472;
  --border:#d7dce2; --accent:#3b5570; --accent-strong:#274056; --header-bg:#eef1f5;
  --edge-stroke:#8a94a3; --edge-text:#5a6472; --link:#1f5aa8;
  --code-bg:#eef1f5; --badge-yes-bg:#c2681d; --badge-no-bg:#3b5570;
  --card-bg:#ffffff; --pill-bg:#eef1f5; --pill-text:#3a424c;
}
:root[data-theme="dark"]{
  --bg:#14181d; --panel-bg:#1c2229; --text:#e7ecf1; --muted:#9aa5b1;
  --border:#333c46; --accent:#7fa8cc; --accent-strong:#a9cdec; --header-bg:#1a2027;
  --edge-stroke:#6b7684; --edge-text:#9aa5b1; --link:#7fb0ff;
  --code-bg:#12161a; --badge-yes-bg:#e08a3d; --badge-no-bg:#5a6472;
  --card-bg:#1c2229; --pill-bg:#242c34; --pill-text:#c8d0d9;
}
*{box-sizing:border-box;}
html,body{margin:0;}
body{
  background:var(--bg); color:var(--text);
  font:15px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
}
a{color:var(--link);}
button{font-family:inherit;}
.visually-hidden{position:absolute; left:-9999px;}

header.top{
  background:var(--header-bg); border-bottom:1px solid var(--border);
  padding:16px 20px;
}
header.top h1{margin:0 0 10px; font-size:20px;}

.phase-strip{
  list-style:none; display:flex; flex-wrap:wrap; gap:8px; padding:0; margin:0 0 14px;
}
.phase-strip li{
  display:flex; align-items:center; gap:6px; font-size:12.5px; color:var(--muted);
  background:var(--pill-bg); border-radius:999px; padding:4px 10px 4px 8px;
}
.phase-dot{width:9px; height:9px; border-radius:50%; background:var(--status-none); flex-shrink:0;}
.phase-strip li[data-status="complete"] .phase-dot{background:var(--status-complete);}
.phase-strip li[data-status="in-progress"] .phase-dot{background:var(--status-progress);}
.phase-strip li[data-status="complete"]{color:var(--text);}

.tabs{
  display:flex; gap:4px; flex-wrap:wrap; border-bottom:1px solid var(--border); margin-top:4px;
}
.tab-btn{
  background:none; border:none; border-bottom:3px solid transparent; color:var(--muted);
  padding:8px 14px; font-size:14px; cursor:pointer; border-radius:6px 6px 0 0;
}
.tab-btn:hover{color:var(--text); background:var(--pill-bg);}
.tab-btn[aria-selected="true"]{color:var(--accent-strong); border-bottom-color:var(--accent); font-weight:600;}
.tab-btn:focus-visible{outline:2px solid var(--focus); outline-offset:2px;}

main{padding:20px; max-width:980px; margin:0 auto;}
.tabpanel{display:none;}
.tabpanel.active{display:block;}

.badge{
  display:inline-block; padding:4px 10px; border-radius:999px;
  font-size:13px; font-weight:600; color:#fff;
}
.badge.yes{background:var(--badge-yes-bg);}
.badge.no{background:var(--badge-no-bg);}
.badge-line{color:var(--muted); font-size:13.5px; margin:6px 0 0;}

.whole-picture p{margin:0 0 10px; font-size:15.5px;}
blockquote.interview{
  border-left:3px solid var(--accent); margin:16px 0; padding:8px 0 8px 14px;
  color:var(--text); font-style:italic;
}
blockquote.interview .label{
  display:block; font-style:normal; font-size:12px; text-transform:uppercase;
  letter-spacing:.04em; color:var(--muted); margin-bottom:4px;
}
.primary-btn{
  background:var(--accent); color:#fff; border:1px solid var(--accent-strong);
  border-radius:8px; padding:10px 18px; font-size:14.5px; font-weight:600; cursor:pointer;
  margin-top:14px;
}
.primary-btn:hover{filter:brightness(1.08);}
.secondary-btn{
  background:none; border:1px solid var(--border); color:var(--text); border-radius:8px;
  padding:8px 14px; font-size:13.5px; cursor:pointer;
}
.secondary-btn:hover{background:var(--pill-bg);}

.diagram-wrap{overflow:auto; padding:4px 0 20px;}
.legend{
  list-style:none; display:flex; flex-wrap:wrap; gap:14px 20px; padding:0; margin:0 0 14px;
  font-size:13px; color:var(--muted);
}
.legend li{display:flex; align-items:center; gap:6px;}
.legend-swatch{width:14px; height:14px; border-radius:4px; border:1.5px solid; display:inline-block;}
svg#diagram-svg{width:100%; height:auto; display:block; max-width:1400px;}
.node-rect{stroke-width:1.5; cursor:pointer; transition:filter .15s;}
.node:hover .node-rect, .node:focus .node-rect{filter:brightness(1.12); outline:none;}
.node:focus .node-rect{stroke-width:3;}
.node-label{font-size:12.5px; font-weight:600; pointer-events:none;}
.node-kind{font-size:10px; letter-spacing:.02em; opacity:.85; pointer-events:none;}
.edge-path{fill:none; stroke:var(--edge-stroke); stroke-width:1.6;}
.edge-label{font-size:9.5px; fill:var(--edge-text);}
.arrowhead-path{fill:var(--edge-stroke);}
.node.active-node .node-rect{
  stroke-width:4; stroke:var(--accent-strong);
  animation:pulse 1.6s ease-in-out infinite;
}
@keyframes pulse{
  0%,100%{filter:brightness(1);}
  50%{filter:brightness(1.25);}
}

.card{
  background:var(--card-bg); border:1px solid var(--border); border-radius:12px;
  padding:18px 20px; margin-bottom:16px;
}
.card h3{margin:0 0 2px; font-size:17px;}
.card-label{color:var(--muted); font-size:12.5px; margin:0 0 12px;}
.card section{margin:14px 0;}
.card section h4{
  margin:0 0 6px; font-size:12px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted);
}
.card section p{margin:0;}
p code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:0.92em;background:rgba(127,127,127,0.14);padding:1px 5px;border-radius:4px}
    pre.snippet{
  background:var(--code-bg); border-radius:8px; padding:10px 12px; overflow-x:auto;
  font-family:ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size:12.8px; margin:0;
}
.snippet-caption{color:var(--muted); font-size:12px; margin:4px 0 0;}
.field-term{
  font-size:19px; font-weight:700; color:var(--accent-strong); margin:0 0 4px; display:block;
}
.check-block{background:var(--pill-bg); border-radius:8px; padding:12px 14px; margin-top:6px;}
.reveal-answer{
  margin-top:10px; padding-top:10px; border-top:1px dashed var(--border); display:none;
}
.reveal-answer.shown{display:block;}
.check-tell{color:var(--muted); font-size:13px; margin-top:8px;}

.copy-btn{
  background:none; border:1px solid var(--border); color:var(--text); border-radius:6px;
  padding:6px 10px; font-size:12.5px; cursor:pointer; margin-top:4px;
}
.copy-btn:hover{background:var(--pill-bg);}
.copy-status{margin-left:8px; font-size:12px; color:var(--muted);}

.tour-controls{
  display:flex; align-items:center; justify-content:space-between; gap:10px; margin-top:14px;
}
.dots{display:flex; gap:6px; flex-wrap:wrap;}
.dot{
  width:9px; height:9px; border-radius:50%; background:var(--border); border:none; cursor:pointer; padding:0;
}
.dot[aria-current="true"]{background:var(--accent);}
.breadcrumb{color:var(--muted); font-size:12.5px; margin:0 0 8px;}

.pill{
  display:inline-block; padding:2px 9px; border-radius:999px; font-size:11.5px; font-weight:600;
  background:var(--pill-bg); color:var(--pill-text); margin-right:6px;
}
.pill.sev-critical{background:var(--sev-critical); color:#fff;}
.pill.sev-high{background:var(--sev-high); color:#fff;}
.pill.sev-medium{background:var(--sev-medium); color:#fff;}
.pill.sev-low{background:var(--sev-low); color:#fff;}
.pill.status-fixed{background:var(--status-complete); color:#fff;}
.pill.status-open{background:var(--pill-bg); color:var(--pill-text);}
.pill.status-skipped{background:var(--pill-bg); color:var(--pill-text);}

details.gap-card{
  background:var(--card-bg); border:1px solid var(--border); border-radius:12px;
  padding:0; margin-bottom:14px;
}
details.gap-card > summary{
  padding:14px 18px; cursor:pointer; font-weight:600; list-style:none; display:flex;
  align-items:center; gap:8px; flex-wrap:wrap;
}
details.gap-card > summary::-webkit-details-marker{display:none;}
details.gap-card > summary::before{content:"\\25B8"; color:var(--muted); margin-right:2px;}
details.gap-card[open] > summary::before{content:"\\25BE";}
details.gap-card .gap-body{padding:0 20px 18px;}
.gap-note{color:var(--muted); font-size:13px; font-style:italic; margin-top:8px;}
.check-mark{color:var(--status-complete);}

.terms-list{list-style:none; padding:0; margin:0;}
.terms-list li{padding:10px 0; border-bottom:1px solid var(--border);}
.terms-list h4{margin:0 0 4px; font-size:15px;}
.terms-list p{margin:0; color:var(--muted);}

.empty-note{
  background:var(--pill-bg); border-radius:10px; padding:16px 18px; color:var(--muted);
}

.portfolio-doc{margin-bottom:26px;}
.portfolio-doc h2.doc-title{font-size:16px; color:var(--muted); text-transform:uppercase; letter-spacing:.03em; margin:0 0 6px;}
.portfolio-doc pre{background:var(--code-bg); padding:10px 12px; border-radius:8px; overflow-x:auto;}

footer.page-footer{
  color:var(--muted); font-size:12.5px; padding:24px 20px 40px; text-align:center;
}

@media (max-width: 560px){
  main{padding:14px;}
  header.top{padding:12px 14px;}
  .tab-btn{padding:8px 10px; font-size:13px;}
  .card{padding:14px;}
}
"""


BASE_JS = r"""
(function(){
  var DATA = JSON.parse(document.getElementById("hub-data").textContent);
  var buildId = DATA.build.id || "build";
  var storageKey = "vibe-to-fde-hub:" + buildId + ":card";

  function esc(s){
    var d = document.createElement("div");
    d.textContent = s == null ? "" : String(s);
    return d.innerHTML;
  }
  // Prose helper: escape, then turn `inline code` into a code span so file names and function names read cleanly.
  function prose(s){
    return esc(s).replace(/`([^`]+)`/g, "<code>$1</code>");
  }

  function copyToClipboard(text, statusEl){
    function done(ok){
      statusEl.textContent = ok ? "copied" : "copy failed - text: " + text;
    }
    if (navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(function(){ done(true); }).catch(function(){ done(false); });
    } else {
      try {
        var ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
        done(true);
      } catch (err){
        done(false);
      }
    }
  }

  function wireCopyButtons(root){
    (root || document).querySelectorAll(".copy-btn").forEach(function(btn){
      if (btn._wired) return;
      btn._wired = true;
      btn.addEventListener("click", function(){
        var text = btn.getAttribute("data-copy");
        var status = btn.parentElement.querySelector(".copy-status");
        if (!status){
          status = document.createElement("span");
          status.className = "copy-status";
          btn.insertAdjacentElement("afterend", status);
        }
        copyToClipboard(text, status);
      });
    });
  }

  // ---- Tabs ----
  var tabButtons = Array.prototype.slice.call(document.querySelectorAll(".tab-btn"));
  var panels = {};
  tabButtons.forEach(function(btn){
    var id = btn.getAttribute("data-tab");
    panels[id] = document.getElementById("panel-" + id);
  });

  function showTab(id){
    tabButtons.forEach(function(btn){
      var isSel = btn.getAttribute("data-tab") === id;
      btn.setAttribute("aria-selected", isSel ? "true" : "false");
    });
    Object.keys(panels).forEach(function(k){
      if (panels[k]) panels[k].classList.toggle("active", k === id);
    });
  }

  tabButtons.forEach(function(btn){
    btn.addEventListener("click", function(){ showTab(btn.getAttribute("data-tab")); });
  });

  // ---- Resources ----
  function renderResources(item){
    if (item.resources_resolved && item.resources_resolved.length){
      return "<ul>" + item.resources_resolved.map(function(r){
        return "<li><a href=\"" + esc(r.url) + "\" target=\"_blank\" rel=\"noopener\">" + esc(r.title) + "</a>" +
          (r.why ? " - " + esc(r.why) : "") + "</li>";
      }).join("") + "</ul>";
    }
    return "<p>Nothing linked yet.</p>";
  }

  // ---- Lessons tour ----
  var tourIds = (DATA.summary.tour_order && DATA.summary.tour_order.length)
    ? DATA.summary.tour_order.filter(function(id){ return !!DATA.components_by_id[id]; })
    : DATA.components.map(function(c){ return c.component_id; });
  // make sure every component appears even if left out of tour_order
  DATA.components.forEach(function(c){
    if (tourIds.indexOf(c.component_id) === -1) tourIds.push(c.component_id);
  });

  var currentIndex = 0;
  try {
    var saved = window.localStorage.getItem(storageKey);
    if (saved !== null){
      var idx = parseInt(saved, 10);
      if (!isNaN(idx) && idx >= 0 && idx < tourIds.length) currentIndex = idx;
    }
  } catch (err) { /* localStorage unavailable, start at card 1 */ }

  function saveIndex(){
    try { window.localStorage.setItem(storageKey, String(currentIndex)); } catch (err) { /* ignore */ }
  }

  var lessonHost = document.getElementById("lesson-card-host");

  function neighborsLabel(i){
    var before = i > 0 ? DATA.components_by_id[tourIds[i - 1]].name : null;
    var after = i < tourIds.length - 1 ? DATA.components_by_id[tourIds[i + 1]].name : null;
    var parts = [];
    parts.push(before ? esc(before) : "start");
    parts.push("<strong>" + esc(DATA.components_by_id[tourIds[i]].name) + "</strong>");
    parts.push(after ? esc(after) : "end");
    return parts.join(" &rarr; ");
  }

  function renderLessonCard(){
    var id = tourIds[currentIndex];
    var c = DATA.components_by_id[id];
    if (!c) return;
    var lesson = c._lesson_resolved;
    var n = tourIds.length;

    var html = "";
    html += "<p class=\"breadcrumb\">" + neighborsLabel(currentIndex) + "</p>";
    html += "<div class=\"card\">";
    html += "<p class=\"card-label\">Card " + (currentIndex + 1) + " of " + n + "</p>";
    html += "<h3>" + esc(c.name) + "</h3>";

    html += "<section><h4>Where this lives</h4>";
    html += "<p>" + (lesson.where ? prose(lesson.where) : "Not recorded yet.") + "</p>";
    if (lesson.snippet){
      html += "<pre class=\"snippet\">" + esc(lesson.snippet) + "</pre>";
      if (lesson.snippet_path) html += "<p class=\"snippet-caption\">" + esc(lesson.snippet_path) + "</p>";
    } else if (lesson.snippet_path) {
      html += "<p class=\"snippet-caption\">" + esc(lesson.snippet_path) + "</p>";
    }
    html += "</section>";

    html += "<section><h4>In plain words</h4><p>" + prose(lesson.plain_words || "Not recorded yet.") + "</p></section>";

    html += "<section><h4>The field term</h4>";
    html += "<span class=\"field-term\">" + esc(lesson.field_term || "Not named yet") + "</span>";
    html += "<p>" + prose(lesson.field_definition || "") + "</p></section>";

    html += "<section><h4>Why it matters for an FDE</h4><p>" + prose(lesson.why_fde_cares || "Not recorded yet.") + "</p></section>";

    if (lesson.bridge){
      html += "<section><h4>Bridge from data science</h4><p>" + prose(lesson.bridge) + "</p></section>";
    }

    html += "<section><h4>Check yourself</h4><div class=\"check-block\">";
    if (lesson.check_question){
      html += "<p>" + prose(lesson.check_question) + "</p>";
      html += "<button class=\"secondary-btn reveal-btn\">Show a model answer</button>";
      html += "<div class=\"reveal-answer\"><p>" + prose(lesson.check_answer || "No model answer recorded yet.") + "</p></div>";
    } else {
      html += "<p>No check question recorded yet.</p>";
    }
    html += "<p class=\"check-tell\">Tell the coach your answer in the terminal.</p>";
    html += "</div></section>";

    if (c.resources && c.resources.length || (c.resources_resolved && c.resources_resolved.length)){
      html += "<section><h4>Learn more</h4>" + renderResources(c) + "</section>";
    }

    html += "<section>";
    html += "<button class=\"copy-btn\" data-copy=\"/vibe-to-fde:explain " + esc(c.component_id) + "\">Ask the coach about this</button>";
    html += "</section>";

    html += "<div class=\"tour-controls\">";
    html += "<button class=\"secondary-btn\" id=\"tour-prev\"" + (currentIndex === 0 ? " disabled" : "") + ">Prev</button>";
    html += "<div class=\"dots\" role=\"tablist\" aria-label=\"Lesson progress\">";
    for (var i = 0; i < n; i++){
      html += "<button class=\"dot\" data-index=\"" + i + "\" aria-current=\"" + (i === currentIndex ? "true" : "false") + "\" aria-label=\"Card " + (i + 1) + "\"></button>";
    }
    html += "</div>";
    html += "<button class=\"secondary-btn\" id=\"tour-next\"" + (currentIndex === n - 1 ? " disabled" : "") + ">Next</button>";
    html += "</div>";

    html += "</div>";
    lessonHost.innerHTML = html;
    wireCopyButtons(lessonHost);

    var revealBtn = lessonHost.querySelector(".reveal-btn");
    if (revealBtn){
      revealBtn.addEventListener("click", function(){
        var ans = lessonHost.querySelector(".reveal-answer");
        ans.classList.add("shown");
        revealBtn.style.display = "none";
      });
    }
    var prevBtn = document.getElementById("tour-prev");
    var nextBtn = document.getElementById("tour-next");
    if (prevBtn) prevBtn.addEventListener("click", function(){ goToCard(currentIndex - 1); });
    if (nextBtn) nextBtn.addEventListener("click", function(){ goToCard(currentIndex + 1); });
    lessonHost.querySelectorAll(".dot").forEach(function(dot){
      dot.addEventListener("click", function(){ goToCard(parseInt(dot.getAttribute("data-index"), 10)); });
    });

    highlightActiveNode();
  }

  function goToCard(i){
    if (i < 0 || i >= tourIds.length) return;
    currentIndex = i;
    saveIndex();
    renderLessonCard();
  }

  function goToComponent(componentId){
    var idx = tourIds.indexOf(componentId);
    if (idx === -1) return;
    currentIndex = idx;
    saveIndex();
    showTab("lessons");
    renderLessonCard();
  }

  function highlightActiveNode(){
    document.querySelectorAll(".node").forEach(function(node){
      var isActive = node.getAttribute("data-component-id") === tourIds[currentIndex];
      node.classList.toggle("active-node", isActive);
    });
  }

  document.addEventListener("keydown", function(evt){
    var lessonsActive = panels.lessons && panels.lessons.classList.contains("active");
    if (!lessonsActive) return;
    if (evt.target && (evt.target.tagName === "INPUT" || evt.target.tagName === "TEXTAREA")) return;
    if (evt.key === "ArrowLeft") goToCard(currentIndex - 1);
    if (evt.key === "ArrowRight") goToCard(currentIndex + 1);
  });

  // ---- Map tab: click a box to jump to its lesson ----
  document.querySelectorAll(".node").forEach(function(node){
    var id = node.getAttribute("data-component-id");
    node.addEventListener("click", function(){ goToComponent(id); });
    node.addEventListener("keydown", function(evt){
      if (evt.key === "Enter" || evt.key === " "){
        evt.preventDefault();
        goToComponent(id);
      }
    });
  });

  // ---- Overview: start the tour ----
  var startBtn = document.getElementById("start-tour-btn");
  if (startBtn){
    startBtn.addEventListener("click", function(){ goToCard(0); showTab("lessons"); });
  }

  // ---- Gaps tab ----
  document.querySelectorAll(".gap-card .reveal-btn").forEach(function(btn){
    btn.addEventListener("click", function(){
      var card = btn.closest(".gap-body");
      var ans = card.querySelector(".reveal-answer");
      ans.classList.add("shown");
      btn.style.display = "none";
    });
  });

  wireCopyButtons(document);

  // ---- Footer: press R to reload ----
  document.addEventListener("keydown", function(evt){
    if (evt.key === "r" || evt.key === "R"){
      if (evt.target && (evt.target.tagName === "INPUT" || evt.target.tagName === "TEXTAREA")) return;
      location.reload();
    }
  });

  renderLessonCard();
})();
"""


# ---------------------------------------------------------------------------
# HTML assembly
# ---------------------------------------------------------------------------

def render_phase_strip(phases: list) -> str:
    items = "".join(
        f'<li data-status="{esc(p["status"])}"><span class="phase-dot"></span>{esc(p["label"])}</li>'
        for p in phases
    )
    return f'<ul class="phase-strip">{items}</ul>'


def render_tabs(has_gaps: bool) -> str:
    tabs = [
        ("overview", "Overview"),
        ("map", "Map"),
        ("lessons", "Lessons"),
        ("gaps", "Gaps"),
        ("portfolio", "Portfolio"),
        ("terms", "Terms"),
    ]
    buttons = "".join(
        f'<button class="tab-btn" role="tab" data-tab="{tid}" aria-selected="{"true" if tid == "overview" else "false"}">{esc(label)}</button>'
        for tid, label in tabs
    )
    return f'<div class="tabs" role="tablist" aria-label="Sections">{buttons}</div>'


def render_overview(data: dict) -> str:
    summary = data["summary"]
    has_llm = bool(summary.get("has_llm"))
    badge_class = "yes" if has_llm else "no"
    badge_text = "Uses an LLM: yes" if has_llm else "Uses an LLM: no"
    badge_note = (
        "That is a real judgment call, not a shortcut: an LLM earns its place here for a reason worth naming."
        if has_llm else
        "That is the right call, not a missing feature: not every build needs a model making decisions."
    )

    whole_picture = summary.get("whole_picture", "")
    if whole_picture:
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", whole_picture.strip()) if s.strip()]
        paragraphs = "".join(f"<p>{esc(s)}</p>" for s in sentences)
    else:
        paragraphs = (
            '<p class="empty-note">The whole picture has not been written yet. '
            "Run the analyze step again, or ask the coach to fill this in.</p>"
        )

    interview = summary.get("interview_sentence", "")
    interview_block = (
        f'<blockquote class="interview"><span class="label">How you\'d say it in an interview</span>{esc(interview)}</blockquote>'
        if interview else ""
    )

    return f"""
    <div class="whole-picture">{paragraphs}</div>
    <span class="badge {badge_class}">{esc(badge_text)}</span>
    <p class="badge-line">{esc(badge_note)}</p>
    {interview_block}
    <button class="primary-btn" id="start-tour-btn">Start the tour</button>
    """


def render_map_tab(components: list, edges: list) -> str:
    svg = generate.render_svg(components, edges)
    legend = generate.render_legend()
    return f'<div class="diagram-wrap">{legend}{svg}</div>'


def render_gap_card(g: dict) -> str:
    lesson = g["_lesson_resolved"]
    sev = g.get("severity", "medium")
    status = g.get("status", "open")
    is_fixed = status == "fixed"
    is_skipped = status == "skipped"

    header = f'<span class="pill sev-{esc(sev)}">{esc(sev)}</span>'
    header += f'<span class="pill status-{esc(status)}">{esc(status)}</span>'
    if is_fixed:
        header += '<span class="check-mark">&#10003;</span>'
    header += f' {esc(g.get("title", g.get("gap_id", "")))}'

    body = ""
    body += "<section><h4>Where this lives</h4>"
    body += f'<p>{esc(lesson["where"]) if lesson["where"] else "Not recorded yet."}</p>'
    if lesson["snippet"]:
        body += f'<pre class="snippet">{esc(lesson["snippet"])}</pre>'
        if lesson["snippet_path"]:
            body += f'<p class="snippet-caption">{esc(lesson["snippet_path"])}</p>'
    elif lesson["snippet_path"]:
        body += f'<p class="snippet-caption">{esc(lesson["snippet_path"])}</p>'
    body += "</section>"

    body += f'<section><h4>In plain words</h4><p>{esc(lesson["plain_words"] or "Not recorded yet.")}</p></section>'

    body += "<section><h4>The field term</h4>"
    body += f'<span class="field-term">{esc(lesson["field_term"] or "Not named yet")}</span>'
    body += f'<p>{esc(lesson["field_definition"] or "")}</p></section>'

    body += f'<section><h4>Why it matters here</h4><p>{esc(lesson["why_it_matters_here"] or g.get("why_it_matters_here", "") or "Not recorded yet.")}</p></section>'

    body += f'<section><h4>The smallest fix</h4><p>{esc(lesson["smallest_fix"] or g.get("smallest_fix", "") or "Not recorded yet.")}</p></section>'

    body += f'<section><h4>How you\'ll know it worked</h4><p>{esc(lesson["how_to_measure"] or g.get("how_to_measure", "") or "Not recorded yet.")}</p></section>'

    body += '<section><h4>Check yourself</h4><div class="check-block">'
    if lesson["check_question"]:
        body += f'<p>{esc(lesson["check_question"])}</p>'
        body += '<button class="secondary-btn reveal-btn">Show a model answer</button>'
        body += f'<div class="reveal-answer"><p>{esc(lesson["check_answer"] or "No model answer recorded yet.")}</p></div>'
    else:
        body += "<p>No check question recorded yet.</p>"
    body += '<p class="check-tell">Tell the coach your answer in the terminal.</p>'
    body += "</div></section>"

    resources_resolved = g.get("resources_resolved")
    if resources_resolved:
        items = "".join(
            f'<li><a href="{esc(r["url"])}" target="_blank" rel="noopener">{esc(r["title"])}</a>'
            f'{" - " + esc(r["why"]) if r.get("why") else ""}</li>'
            for r in resources_resolved
        )
        body += f'<section><h4>Learn more</h4><ul>{items}</ul></section>'

    copy_text = f'/vibe-to-fde:gaps {esc(g.get("gap_id", ""))} {esc(g.get("title", ""))}'
    body += f'<section><button class="copy-btn" data-copy="{copy_text}">Ask the coach about this</button></section>'

    if is_skipped and g.get("learner_notes"):
        body += f'<p class="gap-note">Skipped: {esc(g["learner_notes"])}</p>'

    open_attr = "" if is_fixed else " open"
    return (
        f'<details class="gap-card"{open_attr}><summary>{header}</summary>'
        f'<div class="gap-body">{body}</div></details>'
    )


def render_gaps_tab(gaps_data: dict, build_id: str) -> str:
    if not gaps_data:
        copy_text = f"/vibe-to-fde:gaps {esc(build_id)}"
        return (
            '<div class="empty-note">'
            "<p>Run <code>/vibe-to-fde:gaps " + esc(build_id) + "</code> to fill this in.</p>"
            f'<button class="copy-btn" data-copy="{copy_text}">Copy command</button>'
            "</div>"
        )

    out = []
    strengths = gaps_data.get("strengths") or []
    if strengths:
        out.append("<h3>What this build already does right</h3>")
        for s in strengths:
            out.append(
                '<div class="card">'
                f'<h3>{esc(s.get("title", ""))}</h3>'
                f'<p>{esc(s.get("why_it_is_credible", ""))}</p>'
                "</div>"
            )

    gap_list = gaps_data.get("gaps") or []
    if gap_list:
        out.append("<h3>Gaps to close</h3>")
        for g in gap_list:
            out.append(render_gap_card(g))

    return "".join(out)


def render_portfolio_tab(portfolio_files: list, build_id: str) -> str:
    if not portfolio_files:
        copy_text = f"/vibe-to-fde:portfolio {esc(build_id)}"
        return (
            '<div class="empty-note">'
            "<p>No portfolio files found yet. Run <code>/vibe-to-fde:portfolio " + esc(build_id) + "</code> to write them.</p>"
            f'<button class="copy-btn" data-copy="{copy_text}">Copy command</button>'
            "</div>"
        )
    out = []
    for f in portfolio_files:
        title = f["name"][:-3] if f["name"].endswith(".md") else f["name"]
        out.append(f'<div class="portfolio-doc"><h2 class="doc-title">{esc(title)}</h2>{f["html"]}</div>')
    return "".join(out)


def render_terms_tab(terms: list) -> str:
    if not terms:
        return '<div class="empty-note"><p>No terms recorded yet.</p></div>'
    rows = "".join(
        f'<li><h4>{esc(t["term"])}</h4><p>{esc(t["definition"])}</p></li>'
        for t in terms
    )
    return f'<ul class="terms-list">{rows}</ul>'


def render_html(
    data: dict,
    gaps_data: dict,
    phases: list,
    portfolio_files: list,
    terms: list,
    timestamp: str,
) -> str:
    build = data["build"]
    build_name = build.get("name", build.get("id", "Build"))
    title = f"{esc(build_name)}, learning hub"

    components_by_id = {c["component_id"]: c for c in data["components"]}
    hub_data = {
        "build": build,
        "summary": data["summary"],
        "components": data["components"],
        "components_by_id": components_by_id,
        "edges": data.get("edges", []),
    }
    hub_json = json.dumps(hub_data)
    hub_json_safe = hub_json.replace("</script", "<\\/script")

    overview_html = render_overview(data)
    map_html = render_map_tab(data["components"], data.get("edges", []))
    gaps_html = render_gaps_tab(gaps_data, build.get("id", ""))
    portfolio_html = render_portfolio_tab(portfolio_files, build.get("id", ""))
    terms_html = render_terms_tab(terms)
    tabs_html = render_tabs(bool(gaps_data))
    phase_strip_html = render_phase_strip(phases)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>{BASE_CSS}</style>
</head>
<body>
<header class="top">
  <h1>{esc(build_name)}</h1>
  {phase_strip_html}
  {tabs_html}
</header>
<main>
  <section id="panel-overview" class="tabpanel active">{overview_html}</section>
  <section id="panel-map" class="tabpanel">{map_html}</section>
  <section id="panel-lessons" class="tabpanel"><div id="lesson-card-host"></div></section>
  <section id="panel-gaps" class="tabpanel">{gaps_html}</section>
  <section id="panel-portfolio" class="tabpanel">{portfolio_html}</section>
  <section id="panel-terms" class="tabpanel"><h2>Terms</h2>{terms_html}</section>
</main>
<footer class="page-footer">
  Generated {esc(timestamp)}. If the coach says the hub updated, reload this page (press R).
</footer>
<script id="hub-data" type="application/json">{hub_json_safe}</script>
<script>{BASE_JS}</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a self-contained HTML learning hub from a vibe-to-fde analysis JSON."
    )
    parser.add_argument("analysis", help="Path to analysis.json")
    parser.add_argument("-o", "--output", required=True, help="Path to write the HTML file to")
    parser.add_argument("--gaps", help="Optional path to <id>.gaps.json")
    parser.add_argument("--progress", help="Optional path to .fde/progress.json")
    parser.add_argument("--resources", help="Optional path to skills/learning-resources/resources.yaml")
    parser.add_argument("--portfolio-dir", help="Optional path to a directory with README.md, ARCHITECTURE.md, DECISIONS.md, EVALS.md, DEMO.md")
    parser.add_argument("--open", action="store_true", help="Open the finished hub in the default browser")
    args = parser.parse_args()

    analysis_path = Path(args.analysis)
    if not analysis_path.exists():
        fail(f"file not found: {analysis_path}")

    try:
        data = json.loads(analysis_path.read_text())
    except json.JSONDecodeError as exc:
        fail(f"{analysis_path} is not valid JSON: {exc}")

    generate.validate(data)

    resources_by_id = {}
    if args.resources:
        resources_path = Path(args.resources)
        if not resources_path.exists():
            fail(f"resources file not found: {resources_path}")
        try:
            resources_by_id = generate.load_resources(str(resources_path))
        except Exception as exc:
            fail(f"could not parse resources file {resources_path}: {exc}")
        generate.attach_resources_resolved(data, resources_by_id)

    for c in data["components"]:
        c["_lesson_resolved"] = resolved_component_lesson(c)

    gaps_data = None
    if args.gaps:
        gaps_data = load_gaps(args.gaps)
        for g in gaps_data["gaps"]:
            g["_lesson_resolved"] = resolved_gap_lesson(g)
        if resources_by_id:
            attach_resources_resolved_list(gaps_data["gaps"], resources_by_id)

    progress = None
    if args.progress:
        progress_path = Path(args.progress)
        if not progress_path.exists():
            fail(f"progress file not found: {progress_path}")
        try:
            progress = json.loads(progress_path.read_text())
        except json.JSONDecodeError as exc:
            fail(f"{progress_path} is not valid JSON: {exc}")

    build_id = data["build"].get("id", "")
    build_root = data["build"].get("root", "")
    phases = build_phase_strip(progress, build_id, build_root)

    portfolio_files = []
    if args.portfolio_dir:
        portfolio_dir = Path(args.portfolio_dir)
        if not portfolio_dir.exists():
            fail(f"portfolio directory not found: {portfolio_dir}")
        portfolio_files = load_portfolio(args.portfolio_dir)

    terms = build_terms(data["components"], (gaps_data or {}).get("gaps", []) if gaps_data else [])

    timestamp = data.get("generated_at", "")

    html_out = render_html(data, gaps_data, phases, portfolio_files, terms, timestamp)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_out)

    build_name = data["build"].get("name", data["build"].get("id", "build"))
    n_comp = len(data["components"])
    n_gap = len(gaps_data["gaps"]) if gaps_data else 0
    gap_note = f", {n_gap} gap(s)" if gaps_data else " (no gaps file - run /vibe-to-fde:gaps to add that tab)"
    print(f"Wrote {output_path}, built a {n_comp}-card lesson tour{gap_note} for '{build_name}'.")

    if args.open:
        import webbrowser
        opened = False
        try:
            opened = webbrowser.open(Path(output_path).resolve().as_uri())
        except Exception:
            opened = False
        print("Opened the hub in your browser." if opened else "Could not open a browser automatically; open the file above by double-clicking it.")


if __name__ == "__main__":
    main()
