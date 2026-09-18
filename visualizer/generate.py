#!/usr/bin/env python3
"""
generate.py - turns a vibe-to-fde analysis JSON into a single self-contained
HTML orchestration map.

Usage:
    python3 generate.py analysis.json -o map.html
    python3 generate.py analysis.json -o map.html --resources resources.yaml

Standard library only: json, argparse, html, pathlib. No third-party
packages, no CDN links, no external fonts. The output HTML works fully
offline, opened directly from file://.
"""

import argparse
import html
import json
import sys
from pathlib import Path

REQUIRED_TOP_KEYS = ["build", "generated_at", "summary", "components", "edges", "external_services", "learner_notes"]
REQUIRED_BUILD_KEYS = ["id", "name", "root", "languages"]
REQUIRED_SUMMARY_KEYS = ["one_sentence", "interview_sentence", "has_llm", "overall_shape"]
REQUIRED_COMPONENT_KEYS = ["component_id", "name", "kind", "files", "pattern", "confidence", "evidence", "eli5", "field_definition", "why_fde_cares"]
REQUIRED_EDGE_KEYS = ["from", "to", "relation"]

# Fallback order used when edges don't give us a clean topological order,
# or to break ties among components at the same topological depth.
KIND_ORDER = [
    "entry", "config", "scheduler", "fetcher", "transform",
    "llm-call", "agent", "tool", "retrieval", "router",
    "gate", "store", "notifier", "api", "ui", "other",
]

# Pattern family -> color. Deterministic, gray-blue for plain pipelines,
# warm for anything with a model making decisions, green for gates/verification,
# neutral for storage.
PATTERN_COLORS = {
    "deterministic-pipeline": {"fill": "#3b5570", "stroke": "#24384a", "text": "#eef3f8"},
    "not-applicable": {"fill": "#4a5568", "stroke": "#2d3748", "text": "#eef3f8"},
    "single-pass-llm": {"fill": "#c2681d", "stroke": "#8a4a12", "text": "#fff8f0"},
    "prompt-chain": {"fill": "#c2681d", "stroke": "#8a4a12", "text": "#fff8f0"},
    "router": {"fill": "#b5651d", "stroke": "#7a4414", "text": "#fff8f0"},
    "react-tool-loop": {"fill": "#b3542e", "stroke": "#7a3a1f", "text": "#fff8f0"},
    "planner-executor": {"fill": "#a8471f", "stroke": "#743116", "text": "#fff8f0"},
    "reflection-critique": {"fill": "#a8471f", "stroke": "#743116", "text": "#fff8f0"},
    "verified-agent": {"fill": "#2f7a4f", "stroke": "#1f5636", "text": "#eefbf1"},
    "policy-approval-gated": {"fill": "#2f7a4f", "stroke": "#1f5636", "text": "#eefbf1"},
    "orchestrator-workers": {"fill": "#7a4fae", "stroke": "#553780", "text": "#f6f0ff"},
    "memory-backed-agent": {"fill": "#7a4fae", "stroke": "#553780", "text": "#f6f0ff"},
}
DEFAULT_PATTERN_COLOR = {"fill": "#5a6472", "stroke": "#3a424c", "text": "#f2f4f6"}

# Store/gate kinds override to neutral/green regardless of pattern, per spec.
KIND_COLOR_OVERRIDE = {
    "store": {"fill": "#556270", "stroke": "#374049", "text": "#f2f4f6"},
    "gate": {"fill": "#2f7a4f", "stroke": "#1f5636", "text": "#eefbf1"},
}


def fail(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def validate(data: dict) -> None:
    missing = [k for k in REQUIRED_TOP_KEYS if k not in data]
    if missing:
        fail(f"analysis JSON is missing required top-level key(s): {', '.join(missing)}")

    build = data.get("build", {})
    missing = [k for k in REQUIRED_BUILD_KEYS if k not in build]
    if missing:
        fail(f"analysis JSON 'build' is missing required key(s): {', '.join(missing)}")

    summary = data.get("summary", {})
    missing = [k for k in REQUIRED_SUMMARY_KEYS if k not in summary]
    if missing:
        fail(f"analysis JSON 'summary' is missing required key(s): {', '.join(missing)}")

    if not isinstance(data.get("components"), list) or not data["components"]:
        fail("analysis JSON 'components' must be a non-empty array")

    ids_seen = set()
    for i, c in enumerate(data["components"]):
        missing = [k for k in REQUIRED_COMPONENT_KEYS if k not in c]
        if missing:
            fail(f"components[{i}] is missing required key(s): {', '.join(missing)}")
        if c["component_id"] in ids_seen:
            fail(f"duplicate component_id: {c['component_id']}")
        ids_seen.add(c["component_id"])

    if not isinstance(data.get("edges"), list):
        fail("analysis JSON 'edges' must be an array")
    for i, e in enumerate(data["edges"]):
        missing = [k for k in REQUIRED_EDGE_KEYS if k not in e]
        if missing:
            fail(f"edges[{i}] is missing required key(s): {', '.join(missing)}")


# ---------------------------------------------------------------------------
# Tiny tolerant YAML-ish parser for resources.yaml (flat list of maps only).
# Tries real PyYAML first; falls back to a hand-rolled parser that
# understands exactly this file's shape: a top-level list, each item a map
# with scalar string values, one inline list field (tags: [a, b]).
# ---------------------------------------------------------------------------

def _strip_quotes(s: str) -> str:
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in ("'", '"'):
        return s[1:-1]
    return s


def parse_resources_yaml(text: str) -> list:
    try:
        import yaml  # type: ignore
        data = yaml.safe_load(text)
        if isinstance(data, list):
            return data
    except Exception:
        pass  # fall through to the tolerant hand parser

    items = []
    current = None
    for raw_line in text.splitlines():
        line = raw_line.rstrip("\n")
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- "):
            if current is not None:
                items.append(current)
            current = {}
            stripped = stripped[2:]  # continue parsing this remainder as "key: value"
        if current is None:
            continue
        if ":" not in stripped:
            continue
        key, _, value = stripped.partition(":")
        key = key.strip()
        value = value.strip()
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            current[key] = [_strip_quotes(v) for v in inner.split(",") if v.strip()] if inner else []
        else:
            current[key] = _strip_quotes(value)
    if current is not None:
        items.append(current)
    return items


def load_resources(path: str) -> dict:
    """Return a dict of resource id -> {title, url, why, ...}."""
    text = Path(path).read_text()
    items = parse_resources_yaml(text)
    by_id = {}
    for item in items:
        rid = item.get("id")
        if rid:
            by_id[rid] = item
    return by_id


def attach_resources_resolved(data: dict, resources_by_id: dict) -> None:
    for c in data.get("components", []):
        ids = c.get("resources") or []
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
        resolved.extend(found_resources_resolved(c))
        if resolved:
            c["resources_resolved"] = resolved


def found_resources_resolved(item: dict) -> list:
    """Videos the video-finder agent found on the open web for a card the
    catalog did not cover. They render beside catalog links but carry
    found=True so every renderer can label them 'not yet vetted'."""
    out = []
    for f in item.get("found_resources") or []:
        if not isinstance(f, dict) or not f.get("url"):
            continue
        out.append({
            "title": f.get("title") or f["url"],
            "url": f["url"],
            "why": f.get("why", ""),
            "type": f.get("type", "youtube"),
            "level": f.get("level", ""),
            "source": f.get("source", ""),
            "found": True,
            "vetted": bool(f.get("vetted", False)),
        })
    return out


# ---------------------------------------------------------------------------
# Layout: layered left-to-right, topological where possible, falling back
# to kind order, and to first-appearance order for ties / cycles.
# ---------------------------------------------------------------------------

def compute_layers(components: list, edges: list) -> dict:
    ids = [c["component_id"] for c in components]
    id_set = set(ids)
    first_seen = {cid: i for i, cid in enumerate(ids)}
    kind_by_id = {c["component_id"]: c.get("kind", "other") for c in components}

    adj = {cid: [] for cid in ids}
    indegree = {cid: 0 for cid in ids}
    for e in edges:
        f, t = e.get("from"), e.get("to")
        if f in id_set and t in id_set and f != t:
            adj[f].append(t)
            indegree[t] += 1

    # Kahn's algorithm for a topological layering; components not reachable
    # via a clean DAG (cycles) fall back to appearing at their own layer
    # based on kind order + first appearance, which always terminates.
    layer = {}
    remaining = set(ids)
    indeg = dict(indegree)
    current_layer = 0
    queue = sorted([cid for cid in remaining if indeg[cid] == 0], key=lambda c: first_seen[c])

    while remaining:
        if not queue:
            # Cycle or disconnected remainder: place everything left by
            # kind order, then first appearance, breaking the deadlock.
            def sort_key(cid):
                kind = kind_by_id.get(cid, "other")
                kind_idx = KIND_ORDER.index(kind) if kind in KIND_ORDER else len(KIND_ORDER)
                return (kind_idx, first_seen[cid])

            queue = sorted(remaining, key=sort_key)[:1]

        next_queue = []
        placed_this_round = []
        for cid in queue:
            if cid not in remaining:
                continue
            layer[cid] = current_layer
            remaining.discard(cid)
            placed_this_round.append(cid)

        for cid in placed_this_round:
            for nxt in adj[cid]:
                if nxt in remaining:
                    indeg[nxt] -= 1
                    if indeg[nxt] <= 0 and nxt not in next_queue:
                        next_queue.append(nxt)

        current_layer += 1
        queue = sorted(set(next_queue) & remaining, key=lambda c: first_seen[c])

    return layer


def layout_components(
    components: list,
    edges: list,
    box_w: int = 200,
    box_h: int = 84,
    col_gap: int = 90,
    row_gap: int = 40,
    margin_x: int = 40,
    margin_y: int = 40,
) -> dict:
    """Return {component_id: (x, y, w, h)} in SVG user units.

    box_w/box_h/col_gap/row_gap/margin_x/margin_y default to this module's
    own on-disk map size; a caller (e.g. hub.py) may pass larger values to
    render a bigger diagram without changing this file's own behavior."""
    layer = compute_layers(components, edges)
    ids = [c["component_id"] for c in components]
    first_seen = {cid: i for i, cid in enumerate(ids)}

    by_layer = {}
    for cid in ids:
        by_layer.setdefault(layer[cid], []).append(cid)
    for lyr in by_layer:
        by_layer[lyr].sort(key=lambda c: first_seen[c])

    positions = {}
    max_rows = max((len(v) for v in by_layer.values()), default=1)
    for lyr in sorted(by_layer):
        col_ids = by_layer[lyr]
        x = margin_x + lyr * (box_w + col_gap)
        col_height = len(col_ids) * box_h + (len(col_ids) - 1) * row_gap
        total_height = max_rows * box_h + (max_rows - 1) * row_gap
        y_start = margin_y + max(0, (total_height - col_height) / 2)
        for i, cid in enumerate(col_ids):
            y = y_start + i * (box_h + row_gap)
            positions[cid] = (x, y, box_w, box_h)

    n_layers = (max(by_layer.keys()) + 1) if by_layer else 1
    total_w = margin_x * 2 + n_layers * box_w + (n_layers - 1) * col_gap
    total_h = margin_y * 2 + max_rows * box_h + (max_rows - 1) * row_gap
    return positions, total_w, total_h


# ---------------------------------------------------------------------------
# SVG rendering
# ---------------------------------------------------------------------------

def color_for(component: dict) -> dict:
    kind = component.get("kind", "other")
    if kind in KIND_COLOR_OVERRIDE:
        return KIND_COLOR_OVERRIDE[kind]
    pattern = component.get("pattern", "not-applicable")
    return PATTERN_COLORS.get(pattern, DEFAULT_PATTERN_COLOR)


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def wrap_label(name: str, max_chars: int = 22) -> list:
    words = name.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= max_chars:
            cur = f"{cur} {w}".strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:2] if len(lines) <= 2 else lines[:1] + [lines[1][: max_chars - 1] + "…"]


def render_svg(
    components: list,
    edges: list,
    box_w: int = 200,
    box_h: int = 84,
    col_gap: int = 90,
    row_gap: int = 40,
    margin_x: int = 40,
    margin_y: int = 40,
    label_max_chars: int = 22,
) -> str:
    positions, total_w, total_h = layout_components(
        components, edges,
        box_w=box_w, box_h=box_h, col_gap=col_gap, row_gap=row_gap,
        margin_x=margin_x, margin_y=margin_y,
    )
    comp_by_id = {c["component_id"]: c for c in components}

    parts = []
    parts.append(
        f'<svg id="diagram-svg" viewBox="0 0 {total_w} {total_h}" '
        f'preserveAspectRatio="xMinYMin meet" role="group" aria-label="Component diagram" '
        f'xmlns="http://www.w3.org/2000/svg">'
    )
    parts.append(
        '<defs><marker id="arrowhead" markerWidth="10" markerHeight="10" '
        'refX="8" refY="3" orient="auto" markerUnits="strokeWidth">'
        '<path d="M0,0 L0,6 L9,3 z" class="arrowhead-path"/></marker></defs>'
    )

    # Edges first, so boxes draw on top.
    for i, e in enumerate(edges):
        f_id, t_id = e.get("from"), e.get("to")
        if f_id not in positions or t_id not in positions:
            continue
        fx, fy, fw, fh = positions[f_id]
        tx, ty, tw, th = positions[t_id]
        x1, y1 = fx + fw, fy + fh / 2
        x2, y2 = tx, ty + th / 2
        if fx == tx:  # same layer (self/back edge) - arc it
            x1, y1 = fx + fw / 2, fy + fh
            x2, y2 = tx + tw / 2, ty
        mx = (x1 + x2) / 2
        relation = esc(e.get("relation", ""))
        edge_id = f"edge-{i}"
        parts.append(
            f'<g class="edge" data-edge-index="{i}" tabindex="0" role="button" '
            f'aria-label="Edge {esc(f_id)} to {esc(t_id)}: {relation}">'
            f'<path id="{edge_id}" d="M{x1:.1f},{y1:.1f} C{mx:.1f},{y1:.1f} {mx:.1f},{y2:.1f} {x2:.1f},{y2:.1f}" '
            f'class="edge-path" marker-end="url(#arrowhead)"/>'
            f'<text><textPath href="#{edge_id}" startOffset="45%" class="edge-label">{relation}</textPath></text>'
            f"</g>"
        )

    # Boxes.
    for i, c in enumerate(components):
        cid = c["component_id"]
        if cid not in positions:
            continue
        x, y, w, h = positions[cid]
        colors = color_for(c)
        lines = wrap_label(c.get("name", cid), label_max_chars)
        text_y = y + h / 2 - (len(lines) - 1) * 8
        text_lines = "".join(
            f'<tspan x="{x + w / 2:.1f}" dy="{"0" if j == 0 else "16"}">{esc(line)}</tspan>'
            for j, line in enumerate(lines)
        )
        conf = esc(c.get("confidence", ""))
        kind = esc(c.get("kind", ""))
        parts.append(
            f'<g class="node" tabindex="0" role="button" data-component-id="{esc(cid)}" '
            f'aria-label="{esc(c.get("name", cid))}, kind {kind}, pattern {esc(c.get("pattern",""))}, confidence {conf}">'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="10" '
            f'style="fill:{colors["fill"]};stroke:{colors["stroke"]}" class="node-rect"/>'
            f'<text x="{x + w / 2:.1f}" y="{text_y:.1f}" text-anchor="middle" '
            f'style="fill:{colors["text"]}" class="node-label">{text_lines}</text>'
            f'<text x="{x + w / 2:.1f}" y="{y + h - 8:.1f}" text-anchor="middle" '
            f'style="fill:{colors["text"]}" class="node-kind">{kind} · {conf}</text>'
            f"</g>"
        )

    parts.append("</svg>")
    return "".join(parts)


def render_legend() -> str:
    families = [
        ("Deterministic pipeline / not applicable", PATTERN_COLORS["deterministic-pipeline"]),
        ("LLM-driven pattern (single-pass, chain, router, loop, planner, reflection)", PATTERN_COLORS["single-pass-llm"]),
        ("Verified / policy-gated / gate", KIND_COLOR_OVERRIDE["gate"]),
        ("Store", KIND_COLOR_OVERRIDE["store"]),
        ("Orchestrator-workers / memory-backed", PATTERN_COLORS["orchestrator-workers"]),
    ]
    items = "".join(
        f'<li><span class="legend-swatch" style="background:{c["fill"]};border-color:{c["stroke"]}"></span>{esc(label)}</li>'
        for label, c in families
    )
    return f'<ul class="legend">{items}</ul>'


def render_terms(components: list) -> str:
    rows = "".join(
        f'<div class="term-row">'
        f'<h3>{esc(c.get("name", c["component_id"]))} '
        f'<span class="term-field">({esc(c.get("kind", ""))} · {esc(c.get("pattern", ""))})</span></h3>'
        f'<p>{esc(c.get("eli5", ""))}</p>'
        f"</div>"
        for c in components
    )
    return rows


BASE_CSS = """
:root{
  --bg:#f7f8fa; --panel-bg:#ffffff; --text:#1c2430; --muted:#5a6472;
  --border:#d7dce2; --accent:#3b5570; --header-bg:#eef1f5;
  --edge-stroke:#8a94a3; --edge-text:#5a6472; --link:#1f5aa8;
  --code-bg:#eef1f5; --badge-yes-bg:#c2681d; --badge-no-bg:#3b5570;
}
@media (prefers-color-scheme: dark){
  :root{
    --bg:#14181d; --panel-bg:#1c2229; --text:#e7ecf1; --muted:#9aa5b1;
    --border:#333c46; --accent:#7fa8cc; --header-bg:#1a2027;
    --edge-stroke:#6b7684; --edge-text:#9aa5b1; --link:#7fb0ff;
    --code-bg:#12161a; --badge-yes-bg:#e08a3d; --badge-no-bg:#5a6472;
  }
}
*{box-sizing:border-box;}
body{
  margin:0; background:var(--bg); color:var(--text);
  font:15px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
}
header.top{
  background:var(--header-bg); border-bottom:1px solid var(--border);
  padding:20px 24px;
}
header.top h1{margin:0 0 6px; font-size:22px;}
header.top p{margin:4px 0; color:var(--muted); max-width:70ch;}
.badge{
  display:inline-block; margin-top:8px; padding:4px 10px; border-radius:999px;
  font-size:13px; font-weight:600; color:#fff;
}
.badge.yes{background:var(--badge-yes-bg);}
.badge.no{background:var(--badge-no-bg);}
main.layout{
  display:flex; align-items:flex-start; position:relative;
}
.diagram-wrap{
  flex:1; min-width:0; padding:20px 24px; overflow:auto;
}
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
.edge-path{fill:none; stroke:var(--edge-stroke); stroke-width:1.6; cursor:pointer;}
.edge:hover .edge-path, .edge:focus .edge-path{stroke:var(--accent); stroke-width:2.4; outline:none;}
.edge-label{font-size:9.5px; fill:var(--edge-text); cursor:pointer;}
.arrowhead-path{fill:var(--edge-stroke);}
.edge:hover .arrowhead-path, .edge:focus .arrowhead-path{fill:var(--accent);}
section.terms{padding:8px 24px 40px;}
section.terms h2{font-size:18px;}
.term-row{padding:10px 0; border-bottom:1px solid var(--border);}
.term-row h3{margin:0 0 4px; font-size:14.5px;}
.term-field{color:var(--muted); font-weight:400; font-size:13px;}
.term-row p{margin:0; color:var(--muted);}

#panel{
  width:380px; flex-shrink:0; background:var(--panel-bg); border-left:1px solid var(--border);
  padding:20px; position:sticky; top:0; height:100vh; overflow-y:auto;
}
#panel.hidden{display:none;}
#panel h2{margin:0 0 4px; font-size:17px;}
#panel .meta{color:var(--muted); font-size:13px; margin-bottom:14px;}
#panel section{margin-bottom:16px;}
#panel section h4{margin:0 0 4px; font-size:12px; text-transform:uppercase; letter-spacing:.04em; color:var(--muted);}
#panel section p{margin:0;}
#panel .evidence-item, #panel code{
  display:block; font-family:ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size:12.5px; background:var(--code-bg); padding:4px 8px; border-radius:6px; margin:4px 0;
}
#panel ul{margin:4px 0 0; padding-left:18px;}
#panel a{color:var(--link);}
#close-panel{
  background:none; border:1px solid var(--border); color:var(--text); border-radius:6px;
  padding:4px 10px; cursor:pointer; float:right; font-size:13px;
}
#ask-claude-btn{
  margin-top:6px; padding:8px 14px; border-radius:8px; border:1px solid var(--accent);
  background:var(--accent); color:#fff; cursor:pointer; font-size:13.5px; font-weight:600;
}
#ask-claude-status{margin-left:8px; font-size:12.5px; color:var(--muted);}

@media (max-width: 760px){
  main.layout{flex-direction:column;}
  #panel{
    position:fixed; top:auto; bottom:0; left:0; right:0; width:100%; height:60vh;
    border-left:none; border-top:1px solid var(--border); border-radius:14px 14px 0 0;
    box-shadow:0 -6px 24px rgba(0,0,0,.18); z-index:20;
  }
  .diagram-wrap{padding:14px 14px 30vh;}
  header.top{padding:16px 16px;}
}
"""

BASE_JS = """
(function(){
  var data = JSON.parse(document.getElementById("analysis-data").textContent);
  var componentsById = {};
  data.components.forEach(function(c){ componentsById[c.component_id] = c; });

  var panel = document.getElementById("panel");
  var panelBody = document.getElementById("panel-body");

  function esc(s){
    var d = document.createElement("div");
    d.textContent = s == null ? "" : String(s);
    return d.innerHTML;
  }

  function renderResources(comp){
    if (comp.resources_resolved && comp.resources_resolved.length){
      return "<ul>" + comp.resources_resolved.map(function(r){
        return "<li><a href=\\"" + esc(r.url) + "\\" target=\\"_blank\\" rel=\\"noopener\\">" + esc(r.title) + "</a>" +
          (r.why ? " \\u2014 " + esc(r.why) : "") + "</li>";
      }).join("") + "</ul>";
    }
    if (comp.resources && comp.resources.length){
      return "<ul>" + comp.resources.map(function(id){ return "<li>" + esc(id) + "</li>"; }).join("") + "</ul>";
    }
    return "<p>None listed.</p>";
  }

  function openComponentPanel(id){
    var c = componentsById[id];
    if (!c) return;
    var conf = c.confidence ? " (" + esc(c.confidence) + " confidence)" : "";
    var gaps = (c.typical_gaps_present || []);
    panelBody.innerHTML =
      "<h2>" + esc(c.name) + "</h2>" +
      "<div class=\\"meta\\">" + esc(c.kind) + " \\u00b7 pattern: " + esc(c.pattern) + conf + "</div>" +
      "<section><h4>ELI5</h4><p>" + esc(c.eli5) + "</p></section>" +
      "<section><h4>Field definition</h4><p>" + esc(c.field_definition) + "</p></section>" +
      "<section><h4>Why an FDE cares</h4><p>" + esc(c.why_fde_cares) + "</p></section>" +
      "<section><h4>Evidence</h4>" +
        (c.evidence && c.evidence.length ? c.evidence.map(function(e){ return "<code class=\\"evidence-item\\">" + esc(e) + "</code>"; }).join("") : "<p>None recorded.</p>") +
      "</section>" +
      "<section><h4>Typical gaps present</h4>" +
        (gaps.length ? "<ul>" + gaps.map(function(g){ return "<li>" + esc(g) + "</li>"; }).join("") + "</ul>" : "<p>None recorded.</p>") +
      "</section>" +
      "<section><h4>Resources</h4>" + renderResources(c) + "</section>" +
      "<section>" +
        "<button id=\\"ask-claude-btn\\" data-id=\\"" + esc(c.component_id) + "\\">Ask Claude about this</button>" +
        "<span id=\\"ask-claude-status\\"></span>" +
      "</section>";
    showPanel();
    wireAskClaude();
  }

  function openEdgePanel(index){
    var e = data.edges[index];
    if (!e) return;
    panelBody.innerHTML =
      "<h2>" + esc(e.from) + " \\u2192 " + esc(e.to) + "</h2>" +
      "<div class=\\"meta\\">relation: " + esc(e.relation) + "</div>" +
      "<section><h4>Payload</h4><p>" + esc(e.payload || "Not recorded.") + "</p></section>" +
      "<section><h4>ELI5</h4><p>" + esc(e.eli5 || "Not recorded.") + "</p></section>" +
      "<section><h4>Evidence</h4>" +
        (e.evidence && e.evidence.length ? e.evidence.map(function(ev){ return "<code class=\\"evidence-item\\">" + esc(ev) + "</code>"; }).join("") : "<p>None recorded.</p>") +
      "</section>";
    showPanel();
  }

  function showPanel(){
    panel.classList.remove("hidden");
  }

  function wireAskClaude(){
    var btn = document.getElementById("ask-claude-btn");
    if (!btn) return;
    btn.addEventListener("click", function(){
      var cmd = "/vibe-to-fde:explain " + btn.getAttribute("data-id");
      var status = document.getElementById("ask-claude-status");
      function done(ok){
        status.textContent = ok ? "copied" : "copy failed - command: " + cmd;
      }
      if (navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(cmd).then(function(){ done(true); }).catch(function(){ done(false); });
      } else {
        try {
          var ta = document.createElement("textarea");
          ta.value = cmd;
          document.body.appendChild(ta);
          ta.select();
          document.execCommand("copy");
          document.body.removeChild(ta);
          done(true);
        } catch (err){
          done(false);
        }
      }
    });
  }

  document.getElementById("close-panel").addEventListener("click", function(){
    panel.classList.add("hidden");
  });

  document.querySelectorAll(".node").forEach(function(node){
    var id = node.getAttribute("data-component-id");
    node.addEventListener("click", function(){ openComponentPanel(id); });
    node.addEventListener("keydown", function(evt){
      if (evt.key === "Enter" || evt.key === " "){
        evt.preventDefault();
        openComponentPanel(id);
      }
    });
  });

  document.querySelectorAll(".edge").forEach(function(edge){
    var idx = parseInt(edge.getAttribute("data-edge-index"), 10);
    edge.addEventListener("click", function(){ openEdgePanel(idx); });
    edge.addEventListener("keydown", function(evt){
      if (evt.key === "Enter" || evt.key === " "){
        evt.preventDefault();
        openEdgePanel(idx);
      }
    });
  });
})();
"""


def render_html(data: dict) -> str:
    build = data["build"]
    summary = data["summary"]
    components = data["components"]
    edges = data.get("edges", [])

    has_llm = bool(summary.get("has_llm"))
    badge_class = "yes" if has_llm else "no"
    badge_text = "Uses an LLM: yes" if has_llm else "Uses an LLM: no"

    svg = render_svg(components, edges)
    legend = render_legend()
    terms = render_terms(components)

    title = f"{esc(build.get('name', build.get('id', 'Build')))}, orchestration map"
    analysis_json = json.dumps(data)
    # Escape closing script tags inside embedded JSON so it can't break out
    # of the <script type="application/json"> block.
    analysis_json_safe = analysis_json.replace("</script", "<\\/script")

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
  <h1>{esc(build.get('name', build.get('id', 'Build')))}</h1>
  <p>{esc(summary.get('one_sentence', ''))}</p>
  <p><em>{esc(summary.get('interview_sentence', ''))}</em></p>
  <span class="badge {badge_class}">{esc(badge_text)}</span>
</header>
<main class="layout">
  <div class="diagram-wrap">
    {legend}
    {svg}
  </div>
  <aside id="panel" class="hidden">
    <button id="close-panel" aria-label="Close panel">Close</button>
    <div id="panel-body">
      <p>Click or tab to a box or arrow in the diagram to see details here.</p>
    </div>
  </aside>
</main>
<section class="terms">
  <h2>Terms</h2>
  {terms}
</section>
<script id="analysis-data" type="application/json">{analysis_json_safe}</script>
<script>{BASE_JS}</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a self-contained HTML orchestration map from a vibe-to-fde analysis JSON.")
    parser.add_argument("analysis", help="Path to analysis.json")
    parser.add_argument("-o", "--output", required=True, help="Path to write the HTML file to")
    parser.add_argument("--resources", help="Optional path to skills/learning-resources/resources.yaml")
    parser.add_argument("--open", action="store_true", help="Open the finished map in the default browser")
    args = parser.parse_args()

    analysis_path = Path(args.analysis)
    if not analysis_path.exists():
        fail(f"file not found: {analysis_path}")

    try:
        data = json.loads(analysis_path.read_text())
    except json.JSONDecodeError as exc:
        fail(f"{analysis_path} is not valid JSON: {exc}")

    validate(data)

    if args.resources:
        resources_path = Path(args.resources)
        if not resources_path.exists():
            fail(f"resources file not found: {resources_path}")
        try:
            resources_by_id = load_resources(str(resources_path))
        except Exception as exc:
            fail(f"could not parse resources file {resources_path}: {exc}")
        attach_resources_resolved(data, resources_by_id)

    html_out = render_html(data)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_out)

    build_name = data["build"].get("name", data["build"].get("id", "build"))
    n_comp = len(data["components"])
    n_edge = len(data.get("edges", []))
    print(f"Wrote {output_path}, mapped {n_comp} component(s) and {n_edge} edge(s) for '{build_name}'.")
    if args.open:
        import webbrowser
        opened = False
        try:
            opened = webbrowser.open(Path(output_path).resolve().as_uri())
        except Exception:
            opened = False
        print("Opened the map in your browser." if opened else "Could not open a browser automatically; open the file above by double-clicking it.")


if __name__ == "__main__":
    main()
