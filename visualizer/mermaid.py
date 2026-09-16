#!/usr/bin/env python3
"""
mermaid.py - turns a vibe-to-fde analysis JSON into a GitHub-renderable
Mermaid flowchart.

Usage:
    python3 mermaid.py analysis.json
    python3 mermaid.py analysis.json -o diagram.md
    python3 mermaid.py analysis.json -o diagram.md --direction TB

Standard library only: json, argparse, re, sys, pathlib. No third-party
packages. The output is plain text: a fenced ```mermaid block when the
output file ends in .md, or the raw flowchart source otherwise. Paste it
into any Markdown file GitHub renders (a README, a PR description, a doc
under docs/<build>/) and it draws itself, no server and no build step.
"""

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_TOP_KEYS = ["build", "generated_at", "summary", "components", "edges", "external_services", "learner_notes"]
REQUIRED_BUILD_KEYS = ["id", "name", "root", "languages"]
REQUIRED_SUMMARY_KEYS = ["one_sentence", "interview_sentence", "has_llm", "overall_shape"]
REQUIRED_COMPONENT_KEYS = ["component_id", "name", "kind", "files", "pattern", "confidence", "evidence", "eli5", "field_definition", "why_fde_cares"]
REQUIRED_EDGE_KEYS = ["from", "to", "relation"]

# Same fallback order generate.py uses when edges don't give a clean
# topological order, or to break ties among components at the same depth.
KIND_ORDER = [
    "entry", "config", "scheduler", "fetcher", "transform",
    "llm-call", "agent", "tool", "retrieval", "router",
    "gate", "store", "notifier", "api", "ui", "other",
]

# Pattern family -> color. Mirrors generate.py's PATTERN_COLORS palette,
# collapsed to the five families the task calls out: deterministic, llm,
# gate, store, orchestrator. Store/gate kinds override to their family
# regardless of pattern, same rule generate.py applies.
FAMILY_COLORS = {
    "deterministic": {"fill": "#3b5570", "stroke": "#24384a", "text": "#eef3f8"},
    "llm": {"fill": "#c2681d", "stroke": "#8a4a12", "text": "#fff8f0"},
    "gate": {"fill": "#2f7a4f", "stroke": "#1f5636", "text": "#eefbf1"},
    "store": {"fill": "#556270", "stroke": "#374049", "text": "#f2f4f6"},
    "orchestrator": {"fill": "#7a4fae", "stroke": "#553780", "text": "#f6f0ff"},
    "default": {"fill": "#5a6472", "stroke": "#3a424c", "text": "#f2f4f6"},
}

PATTERN_TO_FAMILY = {
    "deterministic-pipeline": "deterministic",
    "not-applicable": "deterministic",
    "single-pass-llm": "llm",
    "prompt-chain": "llm",
    "router": "llm",
    "react-tool-loop": "llm",
    "planner-executor": "llm",
    "reflection-critique": "llm",
    "verified-agent": "gate",
    "policy-approval-gated": "gate",
    "orchestrator-workers": "orchestrator",
    "memory-backed-agent": "orchestrator",
}

KIND_FAMILY_OVERRIDE = {
    "store": "store",
    "gate": "gate",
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

    if not isinstance(data.get("external_services"), list):
        fail("analysis JSON 'external_services' must be an array")


# ---------------------------------------------------------------------------
# Node id sanitizing. Mermaid node ids need to be safe bare tokens: no
# spaces, quotes, or punctuation that would end the id early. component_id
# values are already kebab/snake case per the schema, but we still sanitize
# in case a build's ids drift, and prefix so nothing collides with a
# Mermaid keyword or starts with a digit.
# ---------------------------------------------------------------------------

def safe_node_id(component_id: str) -> str:
    token = re.sub(r"[^A-Za-z0-9_]", "_", str(component_id))
    if not token or not token[0].isalpha():
        token = f"n_{token}"
    return f"c_{token}"


def safe_service_id(name: str, index: int) -> str:
    token = re.sub(r"[^A-Za-z0-9_]", "_", str(name))
    if not token or not token[0].isalpha():
        token = f"svc_{index}"
    return f"svc_{token}_{index}"


# Characters that break a Mermaid label if left as-is: quotes end the
# quoted label early, parentheses are node-shape syntax, and pipes end an
# edge label early. Replace rather than drop, so the meaning survives.
LABEL_REPLACEMENTS = [
    ('"', "'"),
    ("(", "["),
    (")", "]"),
    ("[", "("),  # placeholder, overwritten below; kept for clarity of intent
    ("|", "/"),
    ("{", "("),
    ("}", ")"),
    ("<", "&lt;"),
    (">", "&gt;"),
    ("#", "no."),
    (";", ","),
    ("\n", " "),
]


def sanitize_label(text: str) -> str:
    """Make a string safe to sit inside a Mermaid quoted label.

    Mermaid breaks on: double quotes (ends the label), parentheses and
    curly braces (node-shape syntax), pipes (edge-label syntax), and
    literal angle brackets outside of an explicit <br/> tag. We keep
    <br/> intact (it is inserted by us, never by input text) and escape
    everything else.
    """
    s = str(text)
    s = s.replace('"', "'")
    s = s.replace("(", "[").replace(")", "]")
    s = s.replace("{", "[").replace("}", "]")
    s = s.replace("|", "/")
    s = s.replace("#", "no.")
    s = s.replace(";", ",")
    s = s.replace("\n", " ").replace("\r", " ")
    # This function only ever runs on raw input fields (name, kind,
    # pattern, relation), never on text that already has our own <br/>
    # tag spliced in, so any angle bracket here came from the source data
    # and is always safe to escape outright.
    s = s.replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def family_for(component: dict) -> str:
    kind = component.get("kind", "other")
    if kind in KIND_FAMILY_OVERRIDE:
        return KIND_FAMILY_OVERRIDE[kind]
    pattern = component.get("pattern", "not-applicable")
    return PATTERN_TO_FAMILY.get(pattern, "default")


# ---------------------------------------------------------------------------
# Ordering: reuse generate.py's approach so components come out in a
# sensible reading order (roughly the order data flows through the build),
# even though Mermaid does its own layout once rendered. We keep it simple:
# a topological pass (Kahn's algorithm) with a kind-order + first-seen
# fallback for cycles or disconnected nodes, same idea as compute_layers.
# ---------------------------------------------------------------------------

def ordered_component_ids(components: list, edges: list) -> list:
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

    order = []
    remaining = set(ids)
    indeg = dict(indegree)
    queue = sorted([cid for cid in remaining if indeg[cid] == 0], key=lambda c: first_seen[c])

    while remaining:
        if not queue:
            def sort_key(cid):
                kind = kind_by_id.get(cid, "other")
                kind_idx = KIND_ORDER.index(kind) if kind in KIND_ORDER else len(KIND_ORDER)
                return (kind_idx, first_seen[cid])

            queue = sorted(remaining, key=sort_key)[:1]

        next_queue = []
        for cid in queue:
            if cid not in remaining:
                continue
            order.append(cid)
            remaining.discard(cid)

        for cid in list(queue):
            if cid not in adj:
                continue
            for nxt in adj[cid]:
                if nxt in remaining:
                    indeg[nxt] -= 1
                    if indeg[nxt] <= 0 and nxt not in next_queue:
                        next_queue.append(nxt)

        queue = sorted(set(next_queue) & remaining, key=lambda c: first_seen[c])

    return order


# ---------------------------------------------------------------------------
# Mermaid rendering
# ---------------------------------------------------------------------------

def render_mermaid(data: dict, direction: str) -> str:
    components = data["components"]
    edges = data.get("edges", [])
    external_services = data.get("external_services", [])

    comp_by_id = {c["component_id"]: c for c in components}
    node_id_by_component = {cid: safe_node_id(cid) for cid in comp_by_id}

    order = ordered_component_ids(components, edges)

    lines = [f"flowchart {direction}"]

    # Component nodes, in flow order.
    for cid in order:
        c = comp_by_id[cid]
        node_id = node_id_by_component[cid]
        name = sanitize_label(c.get("name", cid))
        kind = sanitize_label(c.get("kind", ""))
        pattern = sanitize_label(c.get("pattern", ""))
        label = f"{name}<br/><small>{kind} &middot; {pattern}</small>"
        lines.append(f'    {node_id}["{label}"]')

    # Edges between components.
    for e in edges:
        f_id, t_id = e.get("from"), e.get("to")
        if f_id not in node_id_by_component or t_id not in node_id_by_component:
            continue
        relation = sanitize_label(e.get("relation", ""))
        from_node = node_id_by_component[f_id]
        to_node = node_id_by_component[t_id]
        if relation:
            lines.append(f"    {from_node} -->|{relation}| {to_node}")
        else:
            lines.append(f"    {from_node} --> {to_node}")

    # External services, in their own subgraph, linked with dashed lines
    # from every component that uses them.
    if external_services:
        lines.append('    subgraph external_services["External services"]')
        for i, svc in enumerate(external_services):
            svc_id = safe_service_id(svc.get("name", f"service-{i}"), i)
            name = sanitize_label(svc.get("name", f"service {i}"))
            kind = sanitize_label(svc.get("kind", ""))
            label = f"{name}<br/><small>{kind}</small>"
            lines.append(f'        {svc_id}(["{label}"])')
        lines.append("    end")

        for i, svc in enumerate(external_services):
            svc_id = safe_service_id(svc.get("name", f"service-{i}"), i)
            for user_id in svc.get("used_by", []) or []:
                if user_id not in node_id_by_component:
                    continue
                from_node = node_id_by_component[user_id]
                lines.append(f"    {from_node} -.-> {svc_id}")

    # classDef styling by pattern family, matching generate.py's palette.
    lines.append("")
    for family, colors in FAMILY_COLORS.items():
        lines.append(
            f"    classDef family_{family} fill:{colors['fill']},stroke:{colors['stroke']},"
            f"color:{colors['text']},stroke-width:1.5px;"
        )
    lines.append(
        f"    classDef external fill:{FAMILY_COLORS['default']['fill']},"
        f"stroke:{FAMILY_COLORS['default']['stroke']},color:{FAMILY_COLORS['default']['text']},"
        "stroke-width:1px,stroke-dasharray:4 3;"
    )

    # Assign each node to its family class.
    by_family = {}
    for cid in order:
        family = family_for(comp_by_id[cid])
        by_family.setdefault(family, []).append(node_id_by_component[cid])
    for family, node_ids in by_family.items():
        lines.append(f"    class {','.join(node_ids)} family_{family};")

    if external_services:
        svc_ids = [safe_service_id(svc.get("name", f"service-{i}"), i) for i, svc in enumerate(external_services)]
        lines.append(f"    class {','.join(svc_ids)} external;")

    return "\n".join(lines) + "\n"


def check_output_sane(mermaid_source: str) -> None:
    """A cheap, dependency-free sanity check on the emitted Mermaid text:
    every node id referenced by an edge or a class line is defined by a
    node or subgraph declaration line, and no unescaped double quote,
    parenthesis, curly brace, or pipe sneaks into a label body.
    """
    defined_ids = set()
    for m in re.finditer(r'^\s{0,8}(\w+)\[', mermaid_source, re.MULTILINE):
        defined_ids.add(m.group(1))
    for m in re.finditer(r'^\s{0,8}(\w+)\(\[', mermaid_source, re.MULTILINE):
        defined_ids.add(m.group(1))
    for m in re.finditer(r'^\s{0,8}subgraph\s+(\w+)', mermaid_source, re.MULTILINE):
        defined_ids.add(m.group(1))

    used_ids = set()
    for m in re.finditer(r'^\s{0,8}(\w+)\s*(?:-->|-\.->)', mermaid_source, re.MULTILINE):
        used_ids.add(m.group(1))
    for m in re.finditer(r'(?:-->|-\.->)\s*(?:\|[^|]*\|\s*)?(\w+)', mermaid_source):
        used_ids.add(m.group(1))

    undefined = used_ids - defined_ids
    if undefined:
        fail(f"internal error: mermaid output references undefined node id(s): {', '.join(sorted(undefined))}")

    for line_no, line in enumerate(mermaid_source.splitlines(), start=1):
        m = re.search(r'\["(.*)"\]', line)
        if not m:
            continue
        label = m.group(1)
        if re.search(r'(?<!&lt;)(?<!&gt;)[(){}|]', label.replace("<br/>", "")):
            fail(f"internal error: unescaped special character in label at line {line_no}: {label!r}")
        if '"' in label:
            fail(f"internal error: unescaped double quote in label at line {line_no}: {label!r}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate a GitHub-renderable Mermaid flowchart from a vibe-to-fde analysis JSON."
    )
    parser.add_argument("analysis", help="Path to analysis.json")
    parser.add_argument("-o", "--output", help="Path to write the diagram to. Prints to stdout if omitted.")
    parser.add_argument(
        "--direction", choices=["LR", "TB"], default="LR",
        help="Flowchart direction: LR (left to right, default) or TB (top to bottom)."
    )
    args = parser.parse_args()

    analysis_path = Path(args.analysis)
    if not analysis_path.exists():
        fail(f"file not found: {analysis_path}")

    try:
        data = json.loads(analysis_path.read_text())
    except json.JSONDecodeError as exc:
        fail(f"{analysis_path} is not valid JSON: {exc}")

    validate(data)

    mermaid_source = render_mermaid(data, args.direction)
    check_output_sane(mermaid_source)

    wrap_in_fence = bool(args.output) and str(args.output).endswith(".md")
    final_text = f"```mermaid\n{mermaid_source}```\n" if wrap_in_fence else mermaid_source

    build_name = data["build"].get("name", data["build"].get("id", "build"))
    n_comp = len(data["components"])
    n_edge = len(data.get("edges", []))
    n_svc = len(data.get("external_services", []))

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(final_text)
        print(
            f"Wrote {output_path}, mapped {n_comp} component(s), {n_edge} edge(s), and "
            f"{n_svc} external service(s) for '{build_name}'."
        )
    else:
        print(final_text, end="")
        print(
            f"# Mapped {n_comp} component(s), {n_edge} edge(s), and {n_svc} external service(s) "
            f"for '{build_name}'.",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
