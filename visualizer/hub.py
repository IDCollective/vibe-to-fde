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

# Welcome tab: the six phases past intake, in curriculum order, each with one
# plain line. Statuses are read off the same phase strip the rest of the
# page uses (phases[1:], skipping Intake).
WELCOME_PHASES = [
    ("Breakdown", "The coach reads your code and turns each piece into a lesson."),
    ("Gaps", "Together you find what is missing, before it becomes a lesson learned the hard way."),
    ("Portfolio", "Turn what you now understand into words a hiring FDE can trust."),
    ("Project 1: system design", "Design a small system on paper before you touch a line of code."),
    ("Project 2: hybrid RAG", "Build a retrieval system with evals and loop engineering, for real this time."),
    ("Project 3: your capstone", "Pick your own build and prove you can do this without a guide."),
]

# Welcome tab: the four skill areas from Andrew Ng's AI Engineering Skills
# Map (DeepLearning.AI, August 2026), each in plain words, with the phases
# of this curriculum that exercise it.
SKILLS_MAP = [
    (
        "Building and deploying AI applications",
        "Turning a model call into a working, monitored system, not just a demo.",
        "Project 1, Project 2, and Project 3",
    ),
    (
        "Software engineering fundamentals, such as cost, reliability, and security tradeoffs",
        "The boring decisions that keep a build alive after the demo ends.",
        "Gaps, Project 1, and Project 2",
    ),
    (
        "Using coding agents well",
        "Directing an AI collaborator with clear intent, instead of chatting until something works.",
        "Every phase of this curriculum, most of all Project 1 through Project 3",
    ),
    (
        "Shaping the build, meaning deciding what should be built at all",
        "Knowing when an LLM helps, when it gets in the way, and when nothing beats a cron job.",
        "Portfolio and Project 3",
    ),
]

SKILLS_MAP_URL = "https://www.deeplearning.ai/the-batch/the-ai-engineering-skills-map"

# Welcome tab: the card headings explained in one line each, in the order
# they appear on a lesson card.
CARD_HEADING_HELP = [
    ("Where this lives", "The file and function this concept comes from, in your own build."),
    ("In plain words", "The everyday analogy, before any jargon."),
    ("The field term", "The word FDEs actually use for this, and its short definition."),
    ("Why it matters for an FDE", "The reason this piece would matter in a real deployment, not just on a test."),
    ("Bridge from data science", "How this maps to something you already know."),
    ("Check yourself", "A question to answer out loud in the terminal, with a model answer if you want to peek."),
    (
        "Learn more",
        "Outside reading, only where it exists. Do these before you click Next. "
        "A video is the quick option; an article or code is the deeper one.",
    ),
]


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
                resolved.append({
                    "title": r.get("title", rid),
                    "url": r.get("url", ""),
                    "why": r.get("why", ""),
                    "type": r.get("type", ""),
                    "level": r.get("level", ""),
                })
        resolved.extend(generate.found_resources_resolved(item))
        if resolved:
            item["resources_resolved"] = resolved


# ---------------------------------------------------------------------------
# Resource icons: one small inline SVG per resources.yaml `type`, drawn with
# currentColor so it inherits the surrounding text color in both light and
# dark mode. Used by both the Python-rendered gap cards and the Welcome
# tab's "Read the original" link; the JS side (BASE_JS) carries its own
# copy of the same markup for lesson cards, since those render client-side.
# ---------------------------------------------------------------------------

RESOURCE_ICON_SVG_ATTRS = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'

RESOURCE_ICONS = {
    "youtube": f'<svg {RESOURCE_ICON_SVG_ATTRS}><rect x="3" y="5" width="18" height="14" rx="3"/>'
               f'<path d="M10 9l5 3-5 3V9z" fill="currentColor" stroke="none"/></svg>',
    "github": f'<svg {RESOURCE_ICON_SVG_ATTRS}><path d="M9 6L4 12l5 6"/><path d="M15 6l5 6-5 6"/></svg>',
    "article": f'<svg {RESOURCE_ICON_SVG_ATTRS}><rect x="5" y="3" width="14" height="18" rx="1.5"/>'
               f'<line x1="8" y1="8" x2="16" y2="8"/><line x1="8" y1="12" x2="16" y2="12"/>'
               f'<line x1="8" y1="16" x2="13" y2="16"/></svg>',
    "docs": f'<svg {RESOURCE_ICON_SVG_ATTRS}><path d="M4 5.5C4 4.7 4.7 4 5.5 4H12v16H5.5C4.7 20 4 19.3 4 18.5V5.5z"/>'
            f'<path d="M20 5.5c0-.8-.7-1.5-1.5-1.5H12v16h6.5c.8 0 1.5-.7 1.5-1.5V5.5z"/></svg>',
    "paper": f'<svg {RESOURCE_ICON_SVG_ATTRS}><path d="M7 3h7l4 4v13a1 1 0 01-1 1H7a1 1 0 01-1-1V4a1 1 0 011-1z"/>'
             f'<path d="M14 3v4h4"/><line x1="8.5" y1="12" x2="15.5" y2="12"/>'
             f'<line x1="8.5" y1="15.5" x2="15.5" y2="15.5"/></svg>',
    "community": f'<svg {RESOURCE_ICON_SVG_ATTRS}><circle cx="8.5" cy="8" r="2.5"/><circle cx="16" cy="9" r="2.2"/>'
                 f'<path d="M3.5 19c0-2.8 2.2-5 5-5s5 2.2 5 5"/><path d="M13.5 14.3c2 .2 3.5 1.9 3.5 4"/></svg>',
    "social": f'<svg {RESOURCE_ICON_SVG_ATTRS}><path d="M4 5.5C4 4.7 4.7 4 5.5 4h13c.8 0 1.5.7 1.5 1.5v9c0 .8-.7 1.5-1.5 1.5H9l-4 4v-4H5.5C4.7 15 4 14.3 4 13.5v-8z"/></svg>',
}
RESOURCE_ICON_DEFAULT = f'<svg {RESOURCE_ICON_SVG_ATTRS}><path d="M10 14a3.5 3.5 0 005 0l2-2a3.5 3.5 0 00-5-5l-1 1"/>' \
                        f'<path d="M14 10a3.5 3.5 0 00-5 0l-2 2a3.5 3.5 0 005 5l1-1"/></svg>'

RESOURCE_LABELS = {
    "youtube": "Video",
    "github": "Code to read",
    "article": "Article",
    "docs": "Docs",
    "paper": "Paper",
    "community": "Community",
    "social": "Creator",
}
RESOURCE_LABEL_DEFAULT = "Resource"


def render_resource_row(r: dict) -> str:
    """One "Learn more" row: icon, linked title, a type pill, and the why
    line in muted text. No bullet points. Videos get a warmer pill and a
    short "quick watch" hint, since a rough time estimate isn't tracked."""
    rtype = r.get("type", "")
    icon = RESOURCE_ICONS.get(rtype, RESOURCE_ICON_DEFAULT)
    label = RESOURCE_LABELS.get(rtype, RESOURCE_LABEL_DEFAULT)
    is_video = rtype == "youtube"
    pill_class = "pill pill-video" if is_video else "pill"
    pill_label = "Video, quick watch" if is_video else label
    found_html = ""
    if r.get("found") and not r.get("vetted"):
        found_html = '<span class="pill pill-found" title="The coach found this on the web for this card and checked that the link is real, but nobody has watched it through yet.">Found for you, not yet vetted</span>'
    source_html = f' <span class="resource-source">{esc(r["source"])}</span>' if r.get("found") and r.get("source") else ""
    why_html = f'<p class="resource-why">{esc(r["why"])}</p>' if r.get("why") else ""
    return (
        '<div class="resource-row">'
        f'<span class="resource-icon" aria-hidden="true">{icon}</span>'
        '<div class="resource-body">'
        f'<a href="{esc(r.get("url", ""))}" target="_blank" rel="noopener">{esc(r.get("title", ""))}</a> '
        f'<span class="{pill_class}">{esc(pill_label)}</span>{found_html}{source_html}'
        f'{why_html}'
        '</div></div>'
    )


def render_resource_list(resources_resolved: list) -> str:
    rows = "".join(render_resource_row(r) for r in resources_resolved)
    return f'<div class="resource-list">{rows}</div>'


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
  --focus:#1f5aa8; --pill-video-bg:#c2681d;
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
    --focus:#7fb0ff; --pill-video-bg:#e08a3d;
  }
}
:root[data-theme="light"]{
  --bg:#f7f8fa; --panel-bg:#ffffff; --text:#1c2430; --muted:#5a6472;
  --border:#d7dce2; --accent:#3b5570; --accent-strong:#274056; --header-bg:#eef1f5;
  --edge-stroke:#8a94a3; --edge-text:#5a6472; --link:#1f5aa8;
  --code-bg:#eef1f5; --badge-yes-bg:#c2681d; --badge-no-bg:#3b5570;
  --card-bg:#ffffff; --pill-bg:#eef1f5; --pill-text:#3a424c; --pill-video-bg:#c2681d;
}
:root[data-theme="dark"]{
  --bg:#14181d; --panel-bg:#1c2229; --text:#e7ecf1; --muted:#9aa5b1;
  --border:#333c46; --accent:#7fa8cc; --accent-strong:#a9cdec; --header-bg:#1a2027;
  --edge-stroke:#6b7684; --edge-text:#9aa5b1; --link:#7fb0ff;
  --code-bg:#12161a; --badge-yes-bg:#e08a3d; --badge-no-bg:#5a6472;
  --card-bg:#1c2229; --pill-bg:#242c34; --pill-text:#c8d0d9; --pill-video-bg:#e08a3d;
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
.pill.pill-video{background:var(--pill-video-bg); color:#fff;}
.pill.pill-found{background:transparent; border:1px dashed var(--muted); color:var(--muted); margin-left:6px; cursor:help;}
.resource-source{color:var(--muted); font-size:12px; margin-left:6px;}

.resource-list{display:flex; flex-direction:column; gap:10px; margin:0;}
.resource-row{
  display:flex; gap:10px; align-items:flex-start; padding:10px 12px;
  border:1px solid var(--border); border-radius:10px; background:var(--panel-bg);
}
.resource-icon{flex-shrink:0; width:20px; height:20px; color:var(--accent); margin-top:2px;}
.resource-icon svg{width:100%; height:100%; display:block;}
.resource-icon.inline-icon{
  width:14px; height:14px; display:inline-block; vertical-align:-2px; margin-right:2px;
}
.resource-body{flex:1; min-width:0;}
.resource-body a{font-weight:600;}
.resource-why{margin:4px 0 0; color:var(--muted); font-size:13px;}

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

.how-this-link{
  background:none; border:1px solid var(--border); color:var(--muted); border-radius:999px;
  padding:5px 12px; font-size:12.5px; cursor:pointer; margin-left:10px;
}
.how-this-link:hover{color:var(--text); background:var(--pill-bg);}
header.top .title-row{display:flex; align-items:center; flex-wrap:wrap; gap:4px;}

/* ---- Welcome tab ---- */
.welcome-section{margin-bottom:28px;}
.welcome-section h2{font-size:18px; margin:0 0 8px;}
.welcome-section h3{font-size:14.5px; margin:16px 0 6px; color:var(--accent-strong);}
.welcome-section p{margin:0 0 10px; font-size:15px;}
.welcome-note{color:var(--muted); font-style:italic;}

.welcome-illustration{display:flex; align-items:center; gap:8px; flex-wrap:wrap; margin:14px 0;}
.step-box{
  background:var(--pill-bg); border:1px solid var(--border); border-radius:10px;
  padding:14px 12px; font-size:13.5px; flex:1; min-width:120px; text-align:center;
}
.step-num{
  display:block; font-size:19px; font-weight:700; color:var(--accent-strong); margin-bottom:4px;
}
.step-arrow{font-size:20px; color:var(--muted); flex-shrink:0;}
@media (max-width: 560px){
  .welcome-illustration{flex-direction:column;}
  .step-arrow{transform:rotate(90deg);}
}

/* ---- "How a session works" two-column rhythm ---- */
.session-rhythm{
  display:grid; grid-template-columns:1fr 1fr; gap:1px; border:1px solid var(--border);
  border-radius:10px; overflow:hidden; margin:14px 0;
}
.session-rhythm-col{background:var(--card-bg); padding:0;}
.session-rhythm-col + .session-rhythm-col{border-left:1px solid var(--border);}
.session-rhythm-heading{
  margin:0; padding:10px 14px; font-size:13px; font-weight:700; text-transform:uppercase;
  letter-spacing:.03em; color:var(--accent-strong); background:var(--pill-bg);
  border-bottom:1px solid var(--border);
}
.session-rhythm-steps{list-style:none; margin:0; padding:0;}
.session-rhythm-steps li{
  display:flex; gap:10px; align-items:flex-start; padding:12px 14px; font-size:13.5px;
  border-bottom:1px solid var(--border); min-height:52px;
}
.session-rhythm-steps li:last-child{border-bottom:none;}
.session-rhythm-steps li.rhythm-empty{visibility:hidden;}
.rhythm-num{
  flex-shrink:0; width:20px; height:20px; border-radius:50%; background:var(--accent);
  color:#fff; font-size:11.5px; font-weight:700; display:flex; align-items:center;
  justify-content:center; margin-top:1px;
}
.interviews{margin-top:28px; padding-top:18px; border-top:1px solid var(--border);}
.interviews h2{font-size:18px; margin:0 0 8px;}
.interviews-intro{margin:0 0 14px; font-size:14.5px; color:var(--muted);}
.interview-card{background:var(--card-bg); border:1px solid var(--border); border-radius:10px; padding:14px 16px; margin:0 0 12px;}
.interview-head{display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:8px;}
.interview-date{color:var(--muted); font-size:13px;}
.pill.pill-gate{background:var(--accent); color:#fff;}
.pill.pill-drill{background:var(--pill-bg); color:var(--pill-text);}
.qdots{display:flex; gap:8px; margin:6px 0 4px;}
.qdot{display:inline-block; width:14px; height:14px; border-radius:50%; background:var(--status-none); vertical-align:middle;}
.qdot-own{background:var(--status-complete);}
.qdot-second_try{background:var(--status-progress);}
.qdot-missed{background:transparent; border:2px solid var(--status-none); box-sizing:border-box;}
.qdot-legend{font-size:12.5px; color:var(--muted); margin:6px 0 14px;}
.qdot-legend .qdot{width:11px; height:11px; margin:0 4px 0 10px;}
.qdot-legend .qdot:first-child{margin-left:0;}
.interview-reading{margin:0 0 8px; font-size:14.5px;}
.interview-next{background:var(--pill-bg); border-radius:8px; padding:10px 12px; margin:8px 0;}
.interview-next p{margin:0 0 8px;}
.interview-pass{color:var(--status-complete); font-weight:600; margin:6px 0;}
.interview-revisit{margin:8px 0 0; color:var(--muted); font-size:13px;}
.interview-revisit-list{margin:4px 0 0 18px; font-size:13.5px;}
.interview-revisit-list li{margin:4px 0;}
.revisit-advice{color:var(--muted);}
.copy-btn-small{font-size:12px; padding:2px 8px; margin-left:6px;}
.jump-link{font-weight:600;}
.gate-strip-label{margin:0 0 4px; font-size:12.5px; text-transform:uppercase; letter-spacing:.03em; color:var(--muted);}
.gate-strip{list-style:none; display:flex; flex-wrap:wrap; gap:6px 18px; padding:0; margin:0 0 16px; font-size:13.5px;}
.gate-strip li{display:flex; align-items:center; gap:6px;}
.gate-dot{width:10px; height:10px; border-radius:50%; background:var(--status-none);}
.gate-strip li[data-gate="passed"] .gate-dot{background:var(--status-complete);}
.gate-strip li[data-gate="open"] .gate-dot{background:var(--status-progress);}
.interview-drill{margin-top:10px;}
.interview-drill p{margin:0 0 8px; font-size:14px;}
.rhythm-col-note{
  padding:12px 14px; font-size:13.5px; color:var(--muted); border-top:1px solid var(--border);
  background:var(--pill-bg);
}
.rhythm-col-note strong{color:var(--accent-strong);}
.welcome-two-col{display:grid; grid-template-columns:1fr 1fr; gap:28px; align-items:start;}
@media (max-width: 720px){
  .welcome-two-col{grid-template-columns:1fr;}
}
@media (max-width: 560px){
  .session-rhythm{grid-template-columns:1fr;}
  .session-rhythm-col + .session-rhythm-col{border-left:none; border-top:1px solid var(--border);}
}
.session-tell{
  background:var(--pill-bg); border-radius:8px; padding:10px 14px; font-size:14px; margin:10px 0;
}
.welcome-subhead{font-size:14.5px; font-weight:700; margin:18px 0 6px; color:var(--accent-strong);}
.close-page-list{margin:0; padding-left:20px; font-size:14.5px;}
.close-page-list li{margin-bottom:6px;}

.lessons-intro-note{
  background:var(--pill-bg); border:1px solid var(--accent); border-radius:10px;
  padding:12px 16px; margin-bottom:16px; font-size:13.5px; display:flex;
  gap:12px; align-items:flex-start; justify-content:space-between;
}
.lessons-intro-note p{margin:0 0 4px;}
.lessons-intro-note p:last-child{margin-bottom:0;}
.lessons-intro-dismiss{
  background:none; border:1px solid var(--border); color:var(--muted); border-radius:6px;
  padding:4px 9px; font-size:12px; cursor:pointer; flex-shrink:0;
}
.lessons-intro-dismiss:hover{background:var(--card-bg); color:var(--text);}

/* ---- Mini-map on lesson/gap cards ---- */
.mini-map{margin:0 0 14px;}
.mini-map-band{
  height:170px; width:100%; overflow:hidden; border:1px solid var(--border); border-radius:10px;
  background:var(--panel-bg); pointer-events:none;
}
.mini-map-band svg{width:100%; height:100%; display:block;}
.mini-map-band .node-label{font-size:13px;}
.mini-map-band .node-kind{font-size:9px;}
.mini-map-band .node.mm-dim{opacity:.55;}
.mini-map-band .node.mm-neighbor .node-rect{stroke-width:2;}
.mini-map-band .mm-focus-rect{
  stroke-width:5 !important; stroke:var(--accent-strong) !important;
  filter:drop-shadow(0 0 5px var(--accent)) drop-shadow(0 0 2px var(--accent-strong));
}
.mini-map-band .edge.mm-edge-dim{opacity:.22;}
.mini-map-band .edge.mm-edge-dim .edge-label{opacity:0;}
.mini-map-band .edge.mm-edge-active .edge-path{stroke-width:2.6; stroke:var(--accent-strong);}
.mini-map-band .edge.mm-edge-active .edge-label{font-weight:700; fill:var(--accent-strong);}
.mini-map-caption{color:var(--muted); font-size:12px; margin:6px 0 0;}
.mini-map-link{
  background:none; border:none; color:var(--link); font-size:12px; cursor:pointer;
  padding:0; margin-top:3px; text-decoration:underline; display:inline-block;
}

.check-tell-prominent{
  background:var(--pill-bg); border-left:3px solid var(--accent); border-radius:4px;
  padding:8px 10px; margin:8px 0; font-size:13.5px; font-weight:600; color:var(--accent-strong);
}

.welcome-phase-list{list-style:none; padding:0; margin:0;}
.welcome-phase-list li{
  display:flex; align-items:flex-start; gap:10px; padding:9px 0; border-bottom:1px solid var(--border);
}
.welcome-phase-list li:last-child{border-bottom:none;}
.welcome-phase-list .phase-dot{margin-top:5px;}
.welcome-phase-list li[data-status="complete"] .phase-dot{background:var(--status-complete);}
.welcome-phase-list li[data-status="in-progress"] .phase-dot{background:var(--status-progress);}
.welcome-phase-desc{display:block; color:var(--muted); font-size:13.5px; margin-top:2px;}

.skills-list{list-style:none; padding:0; margin:0;}
.skills-list li{padding:10px 0; border-bottom:1px solid var(--border);}
.skills-list li:last-child{border-bottom:none;}
.skills-list h4{margin:0 0 4px; font-size:14.5px;}
.skills-list p{margin:0 0 4px; font-size:14px;}
.skills-list .exercised-in{color:var(--muted); font-size:12.5px; margin:0;}
.skills-credit{color:var(--muted); font-size:13px; margin-top:12px;}

.card-help-list{list-style:none; padding:0; margin:0;}
.card-help-list li{padding:8px 0; border-bottom:1px solid var(--border);}
.card-help-list li:last-child{border-bottom:none;}
.card-help-list strong{color:var(--accent-strong);}

/* ---- Map intro panel ---- */
.map-intro{
  background:var(--card-bg); border:1px solid var(--border); border-radius:12px;
  margin-bottom:16px; overflow:hidden;
}
.map-intro-toggle{
  width:100%; text-align:left; background:none; border:none; padding:14px 18px;
  font-size:15px; font-weight:600; cursor:pointer; color:var(--text);
  display:flex; align-items:center; justify-content:space-between; gap:10px;
}
.map-intro-toggle:hover{background:var(--pill-bg);}
.map-intro-toggle .chevron{color:var(--muted); font-size:12px;}
.map-intro-body{padding:0 18px 18px;}
.map-intro-body.collapsed{display:none;}
.map-intro-body p{margin:0 0 8px; font-size:14px;}
.map-intro .legend{margin:8px 0 14px;}

/* ---- Map toolbar + zoom/pan viewport ---- */
.map-toolbar{display:flex; gap:8px; margin-bottom:10px;}
.diagram-viewport{
  overflow:hidden; border:1px solid var(--border); border-radius:10px;
  height:68vh; min-height:520px; position:relative; background:var(--panel-bg);
  touch-action:none; cursor:grab;
}
.diagram-viewport.dragging{cursor:grabbing;}
.diagram-pan{
  transform-origin:0 0; width:100%; height:100%; display:flex; align-items:flex-start;
  will-change:transform;
}
.diagram-pan svg#diagram-svg{width:100%; height:auto; max-width:none; display:block;}
.diagram-pan .node-label{font-size:16px; font-weight:600;}
.diagram-pan .node-kind{font-size:12px;}

/* ---- Ask the coach block ---- */
.ask-coach-block{
  background:var(--pill-bg); border:1px solid var(--accent); border-radius:12px;
  padding:18px 20px; margin-top:18px;
}
.ask-coach-block h4{margin:0 0 6px; font-size:16px; color:var(--accent-strong);}
.ask-coach-block p{margin:0 0 12px; font-size:14.5px; color:var(--text);}
.ask-coach-btn{
  display:inline-block; background:var(--accent); color:#fff; border:1px solid var(--accent-strong);
  border-radius:8px; padding:11px 20px; font-size:15px; font-weight:600; cursor:pointer;
}
.ask-coach-btn:hover{filter:brightness(1.08);}
.ask-coach-cmd{
  margin:12px 0 0; background:var(--code-bg); border-radius:8px; padding:9px 12px;
  font-family:ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size:13px; overflow-x:auto;
}

@media (max-width: 560px){
  main{padding:14px;}
  header.top{padding:12px 14px;}
  .tab-btn{padding:8px 10px; font-size:13px;}
  .card{padding:14px;}
  .diagram-viewport{height:52vh;}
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

  // "Ask the coach" blocks on lesson and gap cards: a prominent button that
  // copies the command and swaps its own label for a few seconds instead of
  // adding a separate status span.
  function wireAskCoachButtons(root){
    (root || document).querySelectorAll(".ask-coach-btn").forEach(function(btn){
      if (btn._wired) return;
      btn._wired = true;
      var originalLabel = btn.textContent;
      btn.addEventListener("click", function(){
        var text = btn.getAttribute("data-copy");
        function afterCopy(){
          btn.textContent = "Copied. Now paste it in your terminal and press Enter.";
          window.clearTimeout(btn._resetTimer);
          btn._resetTimer = window.setTimeout(function(){ btn.textContent = originalLabel; }, 4000);
        }
        if (navigator.clipboard && navigator.clipboard.writeText){
          navigator.clipboard.writeText(text).then(afterCopy).catch(afterCopy);
        } else {
          try {
            var ta = document.createElement("textarea");
            ta.value = text;
            document.body.appendChild(ta);
            ta.select();
            document.execCommand("copy");
            document.body.removeChild(ta);
          } catch (err) { /* ignore, still show the paste hint */ }
          afterCopy();
        }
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

  var WELCOMED_KEY = "vibe-to-fde-hub:welcomed";
  var lastTabKey = storageKey.replace(":card", ":last-tab");

  // Set once setupMapZoom has run (below). Called whenever the Map tab
  // becomes the active panel, so the diagram opens readable and centered
  // instead of at whatever pan/zoom it was last left at.
  var mapOnShow = null;
  // Set by a mini-map's "Open the full map" link just before it switches
  // to the Map tab, so mapOnShow centers on that component instead of the
  // tour's current one. Cleared as soon as it is read.
  var pendingMapFocus = null;

  function showTab(id){
    if (!panels[id]) return;
    tabButtons.forEach(function(btn){
      var isSel = btn.getAttribute("data-tab") === id;
      btn.setAttribute("aria-selected", isSel ? "true" : "false");
    });
    Object.keys(panels).forEach(function(k){
      if (panels[k]) panels[k].classList.toggle("active", k === id);
    });
    try {
      window.localStorage.setItem(lastTabKey, id);
      window.localStorage.setItem(WELCOMED_KEY, "1");
    } catch (err) { /* localStorage unavailable */ }
    if (id === "map" && typeof mapOnShow === "function") mapOnShow();
  }

  tabButtons.forEach(function(btn){
    btn.addEventListener("click", function(){ showTab(btn.getAttribute("data-tab")); });
  });

  var howThisLink = document.getElementById("how-this-link");
  if (howThisLink) howThisLink.addEventListener("click", function(){ showTab("welcome"); });

  // First open ever: land on Welcome (already the panel marked active in
  // the HTML, so nothing to do). After that, reopen on whichever tab the
  // learner last had open.
  (function chooseInitialTab(){
    var welcomed = false;
    try { welcomed = window.localStorage.getItem(WELCOMED_KEY) === "1"; } catch (err) { welcomed = false; }
    if (!welcomed) return;
    var last = null;
    try { last = window.localStorage.getItem(lastTabKey); } catch (err) { last = null; }
    showTab(last && panels[last] ? last : "overview");
  })();

  // ---- Resources ----
  // Same icons and labels as hub.py's RESOURCE_ICONS / RESOURCE_LABELS, kept
  // in sync by hand since lesson cards render client-side while gap cards
  // and the Welcome tab render server-side.
  var RESOURCE_ICON_ATTRS = 'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"';
  var RESOURCE_TYPES = {
    youtube: {
      label: "Video",
      icon: "<svg " + RESOURCE_ICON_ATTRS + "><rect x=\"3\" y=\"5\" width=\"18\" height=\"14\" rx=\"3\"/>" +
        "<path d=\"M10 9l5 3-5 3V9z\" fill=\"currentColor\" stroke=\"none\"/></svg>"
    },
    github: {
      label: "Code to read",
      icon: "<svg " + RESOURCE_ICON_ATTRS + "><path d=\"M9 6L4 12l5 6\"/><path d=\"M15 6l5 6-5 6\"/></svg>"
    },
    article: {
      label: "Article",
      icon: "<svg " + RESOURCE_ICON_ATTRS + "><rect x=\"5\" y=\"3\" width=\"14\" height=\"18\" rx=\"1.5\"/>" +
        "<line x1=\"8\" y1=\"8\" x2=\"16\" y2=\"8\"/><line x1=\"8\" y1=\"12\" x2=\"16\" y2=\"12\"/>" +
        "<line x1=\"8\" y1=\"16\" x2=\"13\" y2=\"16\"/></svg>"
    },
    docs: {
      label: "Docs",
      icon: "<svg " + RESOURCE_ICON_ATTRS + "><path d=\"M4 5.5C4 4.7 4.7 4 5.5 4H12v16H5.5C4.7 20 4 19.3 4 18.5V5.5z\"/>" +
        "<path d=\"M20 5.5c0-.8-.7-1.5-1.5-1.5H12v16h6.5c.8 0 1.5-.7 1.5-1.5V5.5z\"/></svg>"
    },
    paper: {
      label: "Paper",
      icon: "<svg " + RESOURCE_ICON_ATTRS + "><path d=\"M7 3h7l4 4v13a1 1 0 01-1 1H7a1 1 0 01-1-1V4a1 1 0 011-1z\"/>" +
        "<path d=\"M14 3v4h4\"/><line x1=\"8.5\" y1=\"12\" x2=\"15.5\" y2=\"12\"/>" +
        "<line x1=\"8.5\" y1=\"15.5\" x2=\"15.5\" y2=\"15.5\"/></svg>"
    },
    community: {
      label: "Community",
      icon: "<svg " + RESOURCE_ICON_ATTRS + "><circle cx=\"8.5\" cy=\"8\" r=\"2.5\"/><circle cx=\"16\" cy=\"9\" r=\"2.2\"/>" +
        "<path d=\"M3.5 19c0-2.8 2.2-5 5-5s5 2.2 5 5\"/><path d=\"M13.5 14.3c2 .2 3.5 1.9 3.5 4\"/></svg>"
    },
    social: {
      label: "Creator",
      icon: "<svg " + RESOURCE_ICON_ATTRS + "><path d=\"M4 5.5C4 4.7 4.7 4 5.5 4h13c.8 0 1.5.7 1.5 1.5v9c0 .8-.7 1.5-1.5 1.5H9l-4 4v-4H5.5C4.7 15 4 14.3 4 13.5v-8z\"/></svg>"
    },
    _default: {
      label: "Resource",
      icon: "<svg " + RESOURCE_ICON_ATTRS + "><path d=\"M10 14a3.5 3.5 0 005 0l2-2a3.5 3.5 0 00-5-5l-1 1\"/>" +
        "<path d=\"M14 10a3.5 3.5 0 00-5 0l-2 2a3.5 3.5 0 005 5l1-1\"/></svg>"
    }
  };

  function renderResourceRow(r){
    var meta = RESOURCE_TYPES[r.type] || RESOURCE_TYPES._default;
    var isVideo = r.type === "youtube";
    var pillClass = "pill" + (isVideo ? " pill-video" : "");
    var pillLabel = isVideo ? "Video, quick watch" : meta.label;
    var foundHtml = (r.found && !r.vetted)
      ? "<span class=\"pill pill-found\" title=\"The coach found this on the web for this card and checked that the link is real, but nobody has watched it through yet.\">Found for you, not yet vetted</span>"
      : "";
    var sourceHtml = (r.found && r.source) ? " <span class=\"resource-source\">" + esc(r.source) + "</span>" : "";
    return "<div class=\"resource-row\"><span class=\"resource-icon\" aria-hidden=\"true\">" + meta.icon + "</span>" +
      "<div class=\"resource-body\">" +
      "<a href=\"" + esc(r.url) + "\" target=\"_blank\" rel=\"noopener\">" + esc(r.title) + "</a> " +
      "<span class=\"" + pillClass + "\">" + esc(pillLabel) + "</span>" + foundHtml + sourceHtml +
      (r.why ? "<p class=\"resource-why\">" + esc(r.why) + "</p>" : "") +
      "</div></div>";
  }

  function renderResources(item){
    if (item.resources_resolved && item.resources_resolved.length){
      return "<div class=\"resource-list\">" + item.resources_resolved.map(renderResourceRow).join("") + "</div>";
    }
    return "<p>Nothing linked yet.</p>";
  }

  // ---- Mini-map: a compact, non-interactive crop of the full diagram,
  // centered and highlighted on one component, for lesson and gap cards ----
  var miniMapCounter = 0;

  function rectBounds(rect){
    return {
      x: parseFloat(rect.getAttribute("x")),
      y: parseFloat(rect.getAttribute("y")),
      w: parseFloat(rect.getAttribute("width")),
      h: parseFloat(rect.getAttribute("height"))
    };
  }

  // Clones the full map's SVG and gives every id inside it a unique suffix,
  // fixing up the marker and textPath references that point at those ids,
  // so several mini-maps can exist in the DOM at once (one per gap card)
  // without colliding.
  function cloneDiagramSvg(suffix){
    var main = document.getElementById("diagram-svg");
    if (!main) return null;
    var clone = main.cloneNode(true);
    clone.removeAttribute("id");
    clone.setAttribute("focusable", "false");
    clone.setAttribute("aria-hidden", "true");
    clone.querySelectorAll("marker[id]").forEach(function(m){
      var oldId = m.id, newId = oldId + suffix;
      m.id = newId;
      clone.querySelectorAll("[marker-end=\"url(#" + oldId + ")\"]").forEach(function(el){
        el.setAttribute("marker-end", "url(#" + newId + ")");
      });
    });
    clone.querySelectorAll("path[id]").forEach(function(p){
      var oldId = p.id, newId = oldId + suffix;
      p.id = newId;
      clone.querySelectorAll("textPath[href=\"#" + oldId + "\"]").forEach(function(tp){
        tp.setAttribute("href", "#" + newId);
      });
    });
    clone.querySelectorAll(".node, .edge").forEach(function(el){
      el.removeAttribute("tabindex");
      el.removeAttribute("role");
    });
    return clone;
  }

  // Highlights the target node, dims everything not touching it (keeping
  // its immediate neighbors readable), highlights the edges that touch it,
  // and crops the clone's viewBox to that neighborhood. Returns the names
  // of upstream/downstream neighbors, or null if the target isn't drawn.
  function styleMiniMap(clone, componentId){
    var neighborIds = {};
    var upstream = [], downstream = [];
    DATA.edges.forEach(function(e){
      if (e.to === componentId){
        neighborIds[e.from] = true;
        var fromC = DATA.components_by_id[e.from];
        if (fromC) upstream.push(fromC.name);
      }
      if (e.from === componentId){
        neighborIds[e.to] = true;
        var toC = DATA.components_by_id[e.to];
        if (toC) downstream.push(toC.name);
      }
    });

    var boxes = [];
    var targetRect = null;
    clone.querySelectorAll(".node").forEach(function(node){
      var cid = node.getAttribute("data-component-id");
      var rect = node.querySelector(".node-rect");
      if (!rect) return;
      if (cid === componentId){
        rect.classList.add("mm-focus-rect");
        targetRect = rect;
        boxes.push(rectBounds(rect));
      } else if (neighborIds[cid]){
        node.classList.add("mm-neighbor");
        boxes.push(rectBounds(rect));
      } else {
        node.classList.add("mm-dim");
      }
    });
    if (!targetRect) return null;

    clone.querySelectorAll(".edge").forEach(function(edgeG){
      var idx = parseInt(edgeG.getAttribute("data-edge-index"), 10);
      var e = DATA.edges[idx];
      if (e && (e.from === componentId || e.to === componentId)){
        edgeG.classList.add("mm-edge-active");
      } else {
        edgeG.classList.add("mm-edge-dim");
      }
    });

    var minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    boxes.forEach(function(b){
      minX = Math.min(minX, b.x);
      minY = Math.min(minY, b.y);
      maxX = Math.max(maxX, b.x + b.w);
      maxY = Math.max(maxY, b.y + b.h);
    });
    var padX = 50, padY = 50;
    minX -= padX; minY -= padY; maxX += padX; maxY += padY;
    clone.setAttribute(
      "viewBox",
      minX.toFixed(1) + " " + minY.toFixed(1) + " " + (maxX - minX).toFixed(1) + " " + (maxY - minY).toFixed(1)
    );
    clone.setAttribute("preserveAspectRatio", "xMidYMid meet");
    clone.removeAttribute("width");
    clone.removeAttribute("height");

    return { upstream: upstream, downstream: downstream };
  }

  // Builds the mini-map DOM node (band + caption + "Open the full map"
  // link) for one component, or returns null when it can't be built (the
  // component is unknown, or the full diagram hasn't drawn that box).
  function buildMiniMap(componentId){
    var c = DATA.components_by_id[componentId];
    if (!c) return null;
    miniMapCounter += 1;
    var clone = cloneDiagramSvg("-mm" + miniMapCounter);
    if (!clone) return null;
    var info = styleMiniMap(clone, componentId);
    if (!info) return null;

    var wrap = document.createElement("div");
    wrap.className = "mini-map";

    var band = document.createElement("div");
    band.className = "mini-map-band";
    band.appendChild(clone);
    wrap.appendChild(band);

    var upstreamText = info.upstream.length ? info.upstream.map(esc).join(", ") : "none";
    var downstreamText = info.downstream.length ? info.downstream.map(esc).join(", ") : "none";
    var caption = document.createElement("p");
    caption.className = "mini-map-caption";
    caption.innerHTML = "Where this piece sits: <strong>" + esc(c.name) + "</strong>. " +
      "Arrows in: " + upstreamText + ". Arrows out: " + downstreamText + ".";
    wrap.appendChild(caption);

    var link = document.createElement("button");
    link.type = "button";
    link.className = "mini-map-link";
    link.textContent = "Open the full map";
    link.addEventListener("click", function(){
      pendingMapFocus = componentId;
      showTab("map");
    });
    wrap.appendChild(link);

    return wrap;
  }

  // Static gap cards each carry a placeholder div (server-rendered) naming
  // the component to center on; fill each one in once, on load.
  function hydrateGapMiniMaps(root){
    (root || document).querySelectorAll(".mini-map-slot").forEach(function(slot){
      var cid = slot.getAttribute("data-component-id");
      var mm = cid ? buildMiniMap(cid) : null;
      if (mm) slot.replaceWith(mm);
      else slot.remove();
    });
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
    html += "<div class=\"mini-map-slot\" data-component-id=\"" + esc(id) + "\"></div>";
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

    html += "<section><h4>Check yourself (answer this in the terminal)</h4><div class=\"check-block\">";
    if (lesson.check_question){
      html += "<p>" + prose(lesson.check_question) + "</p>";
      html += "<p class=\"check-tell-prominent\">This is the question the coach is waiting for. Type your answer in the terminal.</p>";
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

    var explainCmd = "/vibe-to-fde:explain " + c.component_id;
    html += "<div class=\"ask-coach-block\">";
    html += "<h4>Want to dig into any of this more?</h4>";
    html += "<p>Ask the coach in your terminal about this piece.</p>";
    html += "<button class=\"ask-coach-btn\" data-copy=\"" + esc(explainCmd) + "\">Copy the command</button>";
    html += "<pre class=\"ask-coach-cmd\">" + esc(explainCmd) + "</pre>";
    html += "</div>";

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
    wireAskCoachButtons(lessonHost);
    hydrateGapMiniMaps(lessonHost);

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

  // ---- Overview: start the tour (goes to the map first) ----
  var startBtn = document.getElementById("start-tour-btn");
  if (startBtn){
    startBtn.addEventListener("click", function(){ showTab("map"); });
  }

  // ---- Welcome tab: go straight to the overview ----
  var goOverviewBtn = document.getElementById("go-overview-btn");
  if (goOverviewBtn){
    goOverviewBtn.addEventListener("click", function(){ showTab("overview"); });
  }

  // ---- Map tab: collapsible "how to read this map" intro, remembered ----
  (function setupMapIntro(){
    var toggle = document.getElementById("map-intro-toggle");
    var body = document.getElementById("map-intro-body");
    if (!toggle || !body) return;
    var introKey = "vibe-to-fde-hub:" + buildId + ":map-intro-open";
    var open = true;
    try {
      var stored = window.localStorage.getItem(introKey);
      if (stored === "0") open = false;
    } catch (err) { /* ignore */ }
    function setOpen(o){
      open = o;
      body.classList.toggle("collapsed", !open);
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
      try { window.localStorage.setItem(introKey, open ? "1" : "0"); } catch (err) { /* ignore */ }
    }
    setOpen(open);
    toggle.addEventListener("click", function(){ setOpen(!open); });
  })();

  // ---- Map tab: "Begin the cards" jumps straight to lesson card 1 ----
  var beginCardsBtn = document.getElementById("begin-cards-btn");
  if (beginCardsBtn){
    beginCardsBtn.addEventListener("click", function(){ goToCard(0); showTab("lessons"); });
  }

  // ---- Map tab: zoom controls + drag to pan ----
  (function setupMapZoom(){
    var viewport = document.getElementById("diagram-viewport");
    var pan = document.getElementById("diagram-pan");
    if (!viewport || !pan) return;

    var MIN_READABLE_BOX_PX = 230;
    var state = { scale: 1, x: 0, y: 0 };
    function apply(){
      pan.style.transform = "translate(" + state.x + "px," + state.y + "px) scale(" + state.scale + ")";
    }
    function zoomBy(factor){
      state.scale = Math.max(0.4, Math.min(3, state.scale * factor));
      apply();
    }
    function fitAll(){
      state = { scale: 1, x: 0, y: 0 };
      apply();
    }

    function findNode(componentId){
      var nodes = pan.querySelectorAll(".node");
      for (var i = 0; i < nodes.length; i++){
        if (nodes[i].getAttribute("data-component-id") === componentId) return nodes[i];
      }
      return null;
    }

    // The component to open on: the first stop on the tour, or (when there
    // is no tour) the leftmost box in the diagram, i.e. the entry point.
    function pickDefaultComponentId(){
      if (tourIds && tourIds.length) return tourIds[0];
      var nodes = pan.querySelectorAll(".node");
      var best = null, bestX = Infinity;
      nodes.forEach(function(n){
        var rectEl = n.querySelector(".node-rect");
        if (!rectEl) return;
        var x = parseFloat(rectEl.getAttribute("x"));
        if (!isNaN(x) && x < bestX){ bestX = x; best = n.getAttribute("data-component-id"); }
      });
      return best;
    }

    // Zoom to `scale` (or, if omitted, whatever makes a box at least
    // MIN_READABLE_BOX_PX wide on screen) and pan so the given component's
    // box is centered in the viewport. Measures against the "Fit all"
    // (scale 1, no pan) layout, since that is what "a box at that zoom" means.
    function centerOn(componentId, forcedScale){
      var node = findNode(componentId);
      var rectEl = node && node.querySelector(".node-rect");
      if (!rectEl) return false;

      var prevScale = state.scale, prevX = state.x, prevY = state.y;
      state.scale = 1; state.x = 0; state.y = 0;
      apply();

      var vpRect = viewport.getBoundingClientRect();
      var panRect = pan.getBoundingClientRect();
      var boxRect = rectEl.getBoundingClientRect();
      var boxWidthAtFit = boxRect.width;
      if (!boxWidthAtFit){
        state.scale = prevScale; state.x = prevX; state.y = prevY;
        apply();
        return false;
      }

      var targetScale = typeof forcedScale === "number"
        ? forcedScale
        : Math.max(1, MIN_READABLE_BOX_PX / boxWidthAtFit);
      var centerX = boxRect.left - panRect.left + boxRect.width / 2;
      var centerY = boxRect.top - panRect.top + boxRect.height / 2;

      state.scale = targetScale;
      state.x = vpRect.width / 2 - centerX * targetScale;
      state.y = vpRect.height / 2 - centerY * targetScale;
      apply();
      return true;
    }

    // "Readable": the default legible view, centered on the first tour
    // node (or the leftmost entry node when there is no tour).
    function readable(){
      var id = pickDefaultComponentId();
      if (!id || !centerOn(id)) fitAll();
    }

    var zoomInBtn = document.getElementById("zoom-in-btn");
    var zoomOutBtn = document.getElementById("zoom-out-btn");
    var zoomFitBtn = document.getElementById("zoom-fit-btn");
    var zoomReadableBtn = document.getElementById("zoom-readable-btn");
    if (zoomInBtn) zoomInBtn.addEventListener("click", function(){ zoomBy(1.25); });
    if (zoomOutBtn) zoomOutBtn.addEventListener("click", function(){ zoomBy(1 / 1.25); });
    if (zoomFitBtn) zoomFitBtn.addEventListener("click", fitAll);
    if (zoomReadableBtn) zoomReadableBtn.addEventListener("click", readable);

    var dragging = false, startX = 0, startY = 0, startPanX = 0, startPanY = 0;
    viewport.addEventListener("pointerdown", function(evt){
      dragging = true;
      startX = evt.clientX;
      startY = evt.clientY;
      startPanX = state.x;
      startPanY = state.y;
      viewport.classList.add("dragging");
      try { viewport.setPointerCapture(evt.pointerId); } catch (err) { /* ignore */ }
    });
    viewport.addEventListener("pointermove", function(evt){
      if (!dragging) return;
      state.x = startPanX + (evt.clientX - startX);
      state.y = startPanY + (evt.clientY - startY);
      apply();
    });
    function endDrag(){
      dragging = false;
      viewport.classList.remove("dragging");
    }
    viewport.addEventListener("pointerup", endDrag);
    viewport.addEventListener("pointerleave", endDrag);
    viewport.addEventListener("pointercancel", endDrag);

    // Called (via mapOnShow, wired into showTab) every time the Map tab
    // becomes visible: center on wherever the tour currently is, so a
    // learner mid-tour lands back on the box they were reading about.
    mapOnShow = function(){
      var id = pendingMapFocus || (tourIds && tourIds.length ? tourIds[currentIndex] : null);
      pendingMapFocus = null;
      if (!id || !centerOn(id)) readable();
    };
    // The Map tab may already be the active panel (e.g. it was the last
    // tab a returning learner had open, restored before this script ran).
    if (panels.map && panels.map.classList.contains("active")) mapOnShow();
  })();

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
  wireAskCoachButtons(document);
  hydrateGapMiniMaps(document);

  // ---- Portfolio tab: interview practice jump links ----
  document.querySelectorAll(".jump-link[data-jump-component]").forEach(function(a){
    a.addEventListener("click", function(ev){
      ev.preventDefault();
      goToComponent(a.getAttribute("data-jump-component"));
      window.scrollTo(0, 0);
    });
  });
  document.querySelectorAll(".jump-link[data-jump-gap]").forEach(function(a){
    a.addEventListener("click", function(ev){
      ev.preventDefault();
      showTab("gaps");
      var card = document.querySelector('.gap-card[data-gap-id="' + a.getAttribute("data-jump-gap") + '"]');
      if (card){ card.setAttribute("open", ""); card.scrollIntoView({behavior: "smooth", block: "start"}); }
    });
  });

  // ---- Lessons tab: dismissible first-visit note about the rhythm ----
  (function setupLessonsIntroNote(){
    var note = document.getElementById("lessons-intro-note");
    var dismissBtn = document.getElementById("lessons-intro-dismiss");
    if (!note) return;
    var noteKey = "vibe-to-fde-hub:" + buildId + ":lessons-intro-dismissed";
    var dismissed = false;
    try { dismissed = window.localStorage.getItem(noteKey) === "1"; } catch (err) { dismissed = false; }
    if (dismissed) note.style.display = "none";
    if (dismissBtn){
      dismissBtn.addEventListener("click", function(){
        note.style.display = "none";
        try { window.localStorage.setItem(noteKey, "1"); } catch (err) { /* ignore */ }
      });
    }
  })();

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


def render_tabs(has_gaps: bool, has_review: bool = False) -> str:
    tabs = [
        ("welcome", "Welcome"),
        ("overview", "Overview"),
        ("map", "Map"),
        ("lessons", "Lessons"),
        ("gaps", "Gaps"),
    ]
    if has_review:
        tabs.append(("review", "Review"))
    tabs += [
        ("portfolio", "Portfolio"),
        ("terms", "Terms"),
    ]
    buttons = "".join(
        f'<button class="tab-btn" role="tab" data-tab="{tid}" aria-selected="{"true" if tid == "welcome" else "false"}">{esc(label)}</button>'
        for tid, label in tabs
    )
    return f'<div class="tabs" role="tablist" aria-label="Sections">{buttons}</div>'


def render_welcome_tab(phases: list) -> str:
    phase_items = "".join(
        f'<li data-status="{esc(st["status"])}"><span class="phase-dot"></span>'
        f'<div><strong>{esc(label)}</strong><span class="welcome-phase-desc">{esc(desc)}</span></div></li>'
        for (label, desc), st in zip(WELCOME_PHASES, phases[1:])
    )

    skills_items = "".join(
        f'<li><h4>{esc(title)}</h4><p>{esc(line)}</p>'
        f'<p class="exercised-in">Exercised in: {esc(where)}</p></li>'
        for title, line, where in SKILLS_MAP
    )

    card_help_items = "".join(
        f'<li><strong>{esc(heading)}</strong>: {esc(line)}</li>'
        for heading, line in CARD_HEADING_HELP
    )

    return f"""
    <div class="welcome-section">
      <h2>What this is</h2>
      <p>This is a learning page built from your own code: the coach in your terminal read your build and turned every piece of it into a lesson. Nothing here is generic. Every card, term and question on this page points back at a file you actually wrote.</p>
    </div>

    <div class="welcome-section">
      <h2>How a session works</h2>
      <p>Two windows, one session. This page is where you read. The terminal is where you talk to the coach and type your answers. The rhythm alternates between the two:</p>
      <div class="session-rhythm">
        <div class="session-rhythm-col">
          <h3 class="session-rhythm-heading">This page (browser)</h3>
          <ol class="session-rhythm-steps">
            <li><span class="rhythm-num">1</span><span>Read the card, top to bottom.</span></li>
            <li><span class="rhythm-num">2</span><span>At the bottom of the card, Learn more lists a short video or reading picked for that piece. Do it before you answer, if it is there. It is chosen to make the next question easier. A video marked "Found for you, not yet vetted" was found on the web for that card and checked to be a real link, but nobody has watched it through yet, so if it is a dud, tell the coach.</span></li>
            <li><span class="rhythm-num">3</span><span>"Check yourself" asks you one question. Think about it. You can peek at the model answer, but try first.</span></li>
            <li class="rhythm-empty"><span class="rhythm-num">4</span><span>placeholder</span></li>
            <li class="rhythm-empty"><span class="rhythm-num">5</span><span>placeholder</span></li>
            <li><span class="rhythm-num">6</span><span>Click Next. Repeat.</span></li>
          </ol>
          <div class="rhythm-col-note">
            <strong>If you want to go deeper.</strong> Any time you want more than a card gives you, use the big "Ask the coach" button on that card. It copies a command. Switch to your terminal, paste it, and press Enter.
          </div>
        </div>
        <div class="session-rhythm-col">
          <h3 class="session-rhythm-heading">The coach (terminal)</h3>
          <ol class="session-rhythm-steps">
            <li class="rhythm-empty"><span class="rhythm-num">1</span><span>placeholder</span></li>
            <li class="rhythm-empty"><span class="rhythm-num">2</span><span>placeholder</span></li>
            <li class="rhythm-empty"><span class="rhythm-num">3</span><span>placeholder</span></li>
            <li><span class="rhythm-num">4</span><span>Type your answer to that question in the terminal, in your own words, and press Enter.</span></li>
            <li><span class="rhythm-num">5</span><span>The coach replies in a few sentences: confirms, corrects, or adds one idea. Then it says which card is next.</span></li>
            <li class="rhythm-empty"><span class="rhythm-num">6</span><span>placeholder</span></li>
          </ol>
        </div>
      </div>
      <p class="session-tell">The Check yourself question on each card is the same question the coach is waiting for in the terminal. You do not need to copy it over; just answer it there.</p>

      <h3 class="welcome-subhead">If you close the page</h3>
      <ul class="close-page-list">
        <li>Double-click <code>docs/&lt;id&gt;/index.html</code> to reopen this page. It remembers which card you were on.</li>
        <li>In the terminal, <code>/vibe-to-fde:next</code> remembers which phase you are in.</li>
      </ul>

      <p class="welcome-note">The coach waits for you. There is no clock.</p>
    </div>

    <div class="welcome-section">
      <h2>How to read a card</h2>
      <p>Every lesson and gap card on this page uses the same headings:</p>
      <ul class="card-help-list">{card_help_items}</ul>
    </div>

    <div class="welcome-two-col">
      <div class="welcome-section">
        <h2>Where you are going</h2>
        <p>Six phases, in order, after you have told the coach where your code lives:</p>
        <ul class="welcome-phase-list">{phase_items}</ul>
      </div>

      <div class="welcome-section">
        <h2>What you are building toward</h2>
        <p>This curriculum is built around four skill areas from Andrew Ng's AI Engineering Skills Map:</p>
        <ul class="skills-list">{skills_items}</ul>
        <p class="skills-credit">Framework credit: Andrew Ng, DeepLearning.AI, August 2026. <span class="resource-icon inline-icon" aria-hidden="true">{RESOURCE_ICONS["article"]}</span><a href="{esc(SKILLS_MAP_URL)}" target="_blank" rel="noopener">Read the original</a>.</p>
      </div>
    </div>

    <button class="primary-btn" id="go-overview-btn">Go to this build's overview</button>
    """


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
    svg = generate.render_svg(
        components, edges,
        box_w=260, box_h=100, col_gap=120, row_gap=56,
        margin_x=50, margin_y=50, label_max_chars=26,
    )
    legend = generate.render_legend()

    intro = f"""
    <div class="map-intro">
      <button class="map-intro-toggle" id="map-intro-toggle" aria-expanded="true">
        How to read this map <span class="chevron">&#9662;</span>
      </button>
      <div class="map-intro-body" id="map-intro-body">
        <p>Boxes are the pieces of your code the coach found.</p>
        <p>Arrows show who calls whom, and what travels along the way.</p>
        <p>Colors mean the kind of piece:</p>
        {legend}
        <p>The tour visits the boxes in the order the code actually runs. Click any box any time to jump straight to its lesson card.</p>
        <button class="primary-btn" id="begin-cards-btn">Begin the cards</button>
      </div>
    </div>
    """

    toolbar = """
    <div class="map-toolbar">
      <button class="secondary-btn" id="zoom-in-btn" aria-label="Zoom in">+</button>
      <button class="secondary-btn" id="zoom-out-btn" aria-label="Zoom out">&minus;</button>
      <button class="secondary-btn" id="zoom-fit-btn">Fit all</button>
      <button class="secondary-btn" id="zoom-readable-btn">Readable</button>
    </div>
    """

    viewport = f'<div class="diagram-viewport" id="diagram-viewport"><div class="diagram-pan" id="diagram-pan">{svg}</div></div>'

    return intro + toolbar + viewport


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
    component_ids = g.get("component_ids") or []
    if component_ids:
        body += f'<div class="mini-map-slot" data-component-id="{esc(component_ids[0])}"></div>'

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

    body += '<section><h4>Check yourself (answer this in the terminal)</h4><div class="check-block">'
    if lesson["check_question"]:
        body += f'<p>{esc(lesson["check_question"])}</p>'
        body += '<p class="check-tell-prominent">This is the question the coach is waiting for. Type your answer in the terminal.</p>'
        body += '<button class="secondary-btn reveal-btn">Show a model answer</button>'
        body += f'<div class="reveal-answer"><p>{esc(lesson["check_answer"] or "No model answer recorded yet.")}</p></div>'
    else:
        body += "<p>No check question recorded yet.</p>"
    body += '<p class="check-tell">Tell the coach your answer in the terminal.</p>'
    body += "</div></section>"

    resources_resolved = g.get("resources_resolved")
    if resources_resolved:
        body += f'<section><h4>Learn more</h4>{render_resource_list(resources_resolved)}</section>'

    copy_text = f'/vibe-to-fde:gaps {esc(g.get("gap_id", ""))} {esc(g.get("title", ""))}'
    body += (
        '<div class="ask-coach-block">'
        '<h4>Want to dig into any of this more?</h4>'
        '<p>Ask the coach in your terminal about this piece.</p>'
        f'<button class="ask-coach-btn" data-copy="{copy_text}">Copy the command</button>'
        f'<pre class="ask-coach-cmd">{copy_text}</pre>'
        '</div>'
    )

    if is_skipped and g.get("learner_notes"):
        body += f'<p class="gap-note">Skipped: {esc(g["learner_notes"])}</p>'

    open_attr = "" if is_fixed else " open"
    return (
        f'<details class="gap-card" data-gap-id="{esc(g.get("gap_id", ""))}"{open_attr}><summary>{header}</summary>'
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


PHASE_NAMES = {
    "analyze": "Breakdown", "gaps": "Gaps", "portfolio": "Portfolio",
    "system-design": "Project 1, system design", "hybrid-rag": "Project 2, hybrid RAG", "capstone": "Project 3, capstone",
}
PHASE_RERUN = {
    "analyze": "/vibe-to-fde:analyze", "gaps": "/vibe-to-fde:gaps",
    "system-design": "/vibe-to-fde:project system-design", "hybrid-rag": "/vibe-to-fde:project hybrid-rag", "capstone": "/vibe-to-fde:project capstone",
}


def _where_link(where: str, names: dict, tour_index: dict) -> str:
    """Turn an interviewer 'where' value into a human label, linked to the
    card on this page when it is a component or gap id."""
    where = str(where or "")
    if where.startswith("fundamentals:"):
        section = where.split(":", 1)[1].strip() or "fundamentals"
        return f'the {esc(section)} refresher (ask the coach: <code>/vibe-to-fde:explain {esc(section)}</code>)'
    if where.startswith("topic:"):
        return f'the two-minute topic "{esc(where.split(":", 1)[1].strip())}"'
    if where in names:
        kind, label = names[where]
        if kind == "component":
            n = tour_index.get(where)
            card = f"card {n}, " if n else ""
            return f'<a href="#" class="jump-link" data-jump-component="{esc(where)}">{card}{esc(label)}</a>'
        return f'<a href="#" class="jump-link" data-jump-gap="{esc(where)}">the gap "{esc(label)}"</a>'
    return esc(where) if where else "the coach"


def render_interviews(progress: dict, data: dict = None, gaps_data: dict = None, build_id: str = "") -> str:
    """The interview practice block on the Portfolio tab: what a gate and a
    drill are, one card per session with a dot per question, a plain next
    step for a gate that has not passed, jump links to the cards to revisit,
    and a strip of which phase gates are cleared."""
    sessions = (progress or {}).get("interviews") or []
    names = {}
    tour_index = {}
    if data:
        for c in data.get("components", []):
            names[c.get("component_id", "")] = ("component", c.get("name", c.get("component_id", "")))
        for i, cid in enumerate(data.get("summary", {}).get("tour_order") or [], start=1):
            tour_index[cid] = i
    if gaps_data:
        for g in gaps_data.get("gaps", []):
            names[g.get("gap_id", "")] = ("gap", g.get("title", g.get("gap_id", "")))

    intro = (
        '<p class="interviews-intro">Short interviews the coach runs two ways: a <strong>gate</strong> at the end of each phase '
        '(three to five questions; the phase counts as done once it passes) and a <strong>drill</strong> whenever you ask for one. '
        'Nothing is graded. Each one shows what to go back to.</p>'
    )
    if not sessions:
        return (
            '<section class="interviews"><h2>Interview practice</h2>' + intro +
            '<div class="interview-empty"><p>No sessions yet. The first gate runs when you finish the Breakdown cards. '
            'To practice before that, ask for a drill:</p>'
            '<button class="copy-btn" data-copy="/vibe-to-fde:interview">Copy the drill command</button></div></section>'
        )

    cards = []
    for s in list(sessions)[-5:][::-1]:
        is_gate = s.get("mode") == "gate"
        phase = str(s.get("phase") or "")
        phase_name = PHASE_NAMES.get(phase, phase.replace("-", " ").title() if phase else "")
        kind_label = f"Gate: {phase_name}" if is_gate else ("Drill" + (f", {esc(', '.join(s.get('topics') or [])[:60])}" if s.get("topics") else ""))
        pill_class = "pill pill-gate" if is_gate else "pill pill-drill"
        date = str(s.get("date", ""))

        questions = s.get("questions") or []
        asked = int(s.get("asked") or len(questions) or 0)
        own = int(s.get("answered_without_help") or sum(1 for q in questions if q.get("result") == "own"))
        second = sum(1 for q in questions if q.get("result") == "second_try")
        missed = sum(1 for q in questions if q.get("result") == "missed")
        if not questions and asked:
            questions = [{"result": "own"}] * own + [{"result": "second_try"}] * max(asked - own, 0)
            second = max(asked - own, 0)
        dots = "".join(
            f'<span class="qdot qdot-{esc(str(q.get("result", "unknown")))}" title="{esc(str(q.get("topic", "")))}"></span>'
            for q in questions
        )
        parts = [f"You answered {own} of {asked} on your own"]
        if second:
            parts.append(f"{second} needed a second try")
        if missed:
            parts.append(f"{missed} did not land yet")
        reading = "; ".join(parts) + "."

        next_html = ""
        if is_gate:
            if s.get("passed"):
                next_html = f'<p class="interview-pass">Gate passed. {esc(phase_name)} counts as done.</p>'
            else:
                revisit = s.get("revisit") or []
                first = revisit[0] if revisit else None
                target = _where_link(first.get("where") if isinstance(first, dict) else str(first).split(":")[-1].strip(), names, tour_index) if first else "the cards the coach named"
                rerun = PHASE_RERUN.get(phase, "/vibe-to-fde:next")
                next_html = (
                    f'<div class="interview-next"><p><strong>Next step.</strong> Reread {target}, then tell the coach you are ready '
                    f'and it will run the questions again.</p>'
                    f'<button class="copy-btn" data-copy="{esc(rerun)} {esc(build_id)}">Copy the rerun command</button></div>'
                )

        revisit_items = []
        for r in s.get("revisit") or []:
            if isinstance(r, dict):
                where = r.get("where", "")
                topic = r.get("topic", "")
                advice = r.get("advice", "")
            else:
                text = str(r)
                topic, where = (text.split(":", 1) + [""])[:2] if ":" in text else (text, "")
                topic, where, advice = topic.strip(), where.strip(), ""
            link = _where_link(where, names, tour_index)
            drill_term = (topic or where).strip()
            drill = f'<button class="copy-btn copy-btn-small" data-copy="/vibe-to-fde:interview {esc(drill_term)}">Drill this</button>' if drill_term else ""
            advice_html = f' <span class="revisit-advice">{esc(advice)}</span>' if advice else ""
            revisit_items.append(f'<li><strong>{esc(topic)}</strong>, see {link}.{advice_html} {drill}</li>')
        revisit_html = f'<p class="interview-revisit">Come back to:</p><ul class="interview-revisit-list">{"".join(revisit_items)}</ul>' if revisit_items else ""

        cards.append(
            '<div class="interview-card">'
            f'<div class="interview-head"><span class="{pill_class}">{kind_label}</span><span class="interview-date">{esc(date)}</span></div>'
            f'<div class="qdots" aria-label="{esc(reading)}">{dots}</div>'
            f'<p class="interview-reading">{esc(reading)}</p>'
            f'{next_html}{revisit_html}</div>'
        )

    # Gate strip: which phase gates are cleared, from all sessions.
    gate_state = {}
    for s in sessions:
        if s.get("mode") == "gate" and s.get("phase"):
            prev = gate_state.get(s["phase"])
            gate_state[s["phase"]] = bool(s.get("passed")) or bool(prev)
    strip_items = []
    for key in ["analyze", "gaps", "system-design", "hybrid-rag", "capstone"]:
        if key in gate_state:
            st = "passed" if gate_state[key] else "open"
        else:
            st = "none"
        label = {"passed": "passed", "open": "not yet", "none": "not run"}[st]
        strip_items.append(f'<li data-gate="{st}"><span class="gate-dot"></span><span>{esc(PHASE_NAMES[key])}: {label}</span></li>')
    strip_html = '<p class="gate-strip-label">Gates</p><ul class="gate-strip">' + "".join(strip_items) + "</ul>"

    legend = (
        '<p class="qdot-legend"><span class="qdot qdot-own"></span> answered on your own '
        '<span class="qdot qdot-second_try"></span> took a second try '
        '<span class="qdot qdot-missed"></span> did not land yet</p>'
    )
    return (
        '<section class="interviews"><h2>Interview practice</h2>' + intro + strip_html + "".join(cards) + legend +
        '<div class="interview-drill"><p>Practice anytime. A drill pulls questions from your own code and from the things you have been asking the coach.</p>'
        '<button class="copy-btn" data-copy="/vibe-to-fde:interview">Copy the drill command</button></div></section>'
    )


def render_portfolio_tab(portfolio_files: list, build_id: str, progress: dict = None, data: dict = None, gaps_data: dict = None) -> str:
    interviews_html = render_interviews(progress, data, gaps_data, build_id)
    if not portfolio_files:
        copy_text = f"/vibe-to-fde:portfolio {esc(build_id)}"
        return (
            '<div class="empty-note">'
            "<p>No portfolio files found yet. Run <code>/vibe-to-fde:portfolio " + esc(build_id) + "</code> to write them.</p>"
            f'<button class="copy-btn" data-copy="{copy_text}">Copy command</button>'
            "</div>" + interviews_html
        )
    out = []
    for f in portfolio_files:
        title = f["name"][:-3] if f["name"].endswith(".md") else f["name"]
        out.append(f'<div class="portfolio-doc"><h2 class="doc-title">{esc(title)}</h2>{f["html"]}</div>')
    return "".join(out) + interviews_html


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
    progress: dict = None,
    review_html: str = "",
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

    welcome_html = render_welcome_tab(phases)
    overview_html = render_overview(data)
    map_html = render_map_tab(data["components"], data.get("edges", []))
    gaps_html = render_gaps_tab(gaps_data, build.get("id", ""))
    portfolio_html = render_portfolio_tab(portfolio_files, build.get("id", ""), progress, data, gaps_data)
    terms_html = render_terms_tab(terms)
    tabs_html = render_tabs(bool(gaps_data), bool(review_html))
    review_section = f'<section id="panel-review" class="tabpanel"><div class="portfolio-doc review-doc">{review_html}</div></section>' if review_html else ""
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
  <div class="title-row">
    <h1>{esc(build_name)}</h1>
    <button class="how-this-link" id="how-this-link">How this works</button>
  </div>
  {phase_strip_html}
  {tabs_html}
</header>
<main>
  <section id="panel-welcome" class="tabpanel active">{welcome_html}</section>
  <section id="panel-overview" class="tabpanel">{overview_html}</section>
  <section id="panel-map" class="tabpanel">{map_html}</section>
  <section id="panel-lessons" class="tabpanel">
    <div class="lessons-intro-note" id="lessons-intro-note">
      <div>
        <p>Read the card here, then answer its "Check yourself" question out loud in the terminal, in your own words.</p>
        <p>The coach replies there and tells you which card to open next; then click Next here.</p>
        <p>If a card has a Learn more section, do that short video or reading before you answer. It is chosen to make the question easier.</p>
      </div>
      <button class="lessons-intro-dismiss" id="lessons-intro-dismiss">Got it</button>
    </div>
    <div id="lesson-card-host"></div>
  </section>
  <section id="panel-gaps" class="tabpanel">{gaps_html}</section>
  {review_section}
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
    parser.add_argument("--review", help="Optional path to docs/<id>/REVIEW.md, rendered as a Review tab")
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

    review_html = ""
    if args.review:
        review_path = Path(args.review)
        if review_path.exists():
            review_html = markdown_to_html(review_path.read_text())
    html_out = render_html(data, gaps_data, phases, portfolio_files, terms, timestamp, progress, review_html)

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
