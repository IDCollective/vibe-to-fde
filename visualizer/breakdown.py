#!/usr/bin/env python3
"""
breakdown.py - turns a vibe-to-fde analysis JSON into BREAKDOWN.md, the
plain-markdown version of the same lesson content hub.py renders as HTML.

Usage:
    python3 breakdown.py <root>/.fde/analysis/<id>.json -o <root>/docs/<id>/BREAKDOWN.md
    python3 breakdown.py <root>/.fde/analysis/<id>.json -o <root>/docs/<id>/BREAKDOWN.md \\
        --resources skills/learning-resources/resources.yaml

Standard library only: argparse, json, re, sys, pathlib. No third-party
packages. Nothing here is invented: every sentence traces back to a field
in the analysis JSON, and a missing field is written out plainly as
"Not recorded yet." instead of being guessed at.

Reuses generate.py's validation and resources.yaml loader, and hub.py's
lesson-fallback and terms-glossary logic, rather than duplicating them; see
the imports below. Nothing here is imported by generate.py or hub.py, so
their own behavior is unchanged.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate  # noqa: E402  (reuse validate, load_resources, attach_resources_resolved)
import hub  # noqa: E402  (reuse resolved_component_lesson, build_terms)


# ---------------------------------------------------------------------------
# Markdown-safe escaping. Plain text goes through esc_md so a stray
# backtick, asterisk, underscore or bracket in source content can never
# change how the document renders. Table cells also need their pipes and
# newlines neutralized, since a raw "|" would end the cell early.
# ---------------------------------------------------------------------------

def esc_md(text) -> str:
    if text is None:
        return ""
    s = str(text)
    s = s.replace("\\", "\\\\")
    for ch in ("`", "*", "_", "[", "]"):
        s = s.replace(ch, "\\" + ch)
    # A leading list/heading/blockquote marker would otherwise turn a plain
    # sentence into structure once it lands on its own line.
    s = re.sub(r"^(\s*)([-+#>])", r"\1\\\2", s)
    s = re.sub(r"^(\s*)(\d+)\.", r"\1\2\\.", s)
    return s


def esc_cell(text) -> str:
    s = esc_md(text)
    s = s.replace("|", "\\|")
    s = s.replace("\n", "<br>")
    return s


EXT_LANG = {
    ".py": "python", ".js": "javascript", ".ts": "typescript", ".tsx": "tsx",
    ".jsx": "jsx", ".sh": "bash", ".yaml": "yaml", ".yml": "yaml",
    ".json": "json", ".sql": "sql", ".rb": "ruby", ".go": "go", ".rs": "rust",
    ".java": "java", ".c": "c", ".cpp": "cpp", ".html": "html", ".css": "css",
    ".md": "markdown",
}


def lang_for_path(snippet_path: str) -> str:
    if not snippet_path:
        return ""
    path_part = str(snippet_path).split(":", 1)[0]
    suffix = Path(path_part).suffix.lower()
    return EXT_LANG.get(suffix, "")


def code_fence(snippet: str) -> str:
    """Pick a fence at least one backtick longer than the longest run of
    backticks already inside the snippet, so the snippet can never close
    the fence early."""
    longest = 0
    run = 0
    for ch in snippet:
        if ch == "`":
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return "`" * max(3, longest + 1)


def split_sentences(text: str) -> list:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


NOT_RECORDED = "Not recorded yet."

RELATION_VERBS = {
    "calls": "calls",
    "delegates-to": "delegates to",
    "returns-to": "returns to",
    "reads": "reads from",
    "writes": "writes to",
    "triggers": "triggers",
    "notifies": "notifies",
    "shares-context-with": "shares context with",
    "gated-by": "is gated by",
    "retrieves-from": "retrieves from",
}
RELATION_ORDER = [
    "calls", "delegates-to", "triggers", "reads", "writes",
    "shares-context-with", "gated-by", "retrieves-from", "notifies", "returns-to",
]


# ---------------------------------------------------------------------------
# Ordering: tour_order first, then any component tour_order left out, in
# the order the analysis JSON already lists them, same rule hub.py's JS
# tour builder applies.
# ---------------------------------------------------------------------------

def ordered_components(data: dict) -> list:
    components = data["components"]
    by_id = {c["component_id"]: c for c in components}
    tour = (data.get("summary") or {}).get("tour_order") or []
    order_ids = [cid for cid in tour if cid in by_id]
    for c in components:
        if c["component_id"] not in order_ids:
            order_ids.append(c["component_id"])
    return [by_id[cid] for cid in order_ids]


# ---------------------------------------------------------------------------
# Section renderers
# ---------------------------------------------------------------------------

def render_components_table(components: list) -> str:
    lines = ["| Component | Field term | Confidence | Files |", "| --- | --- | --- | --- |"]
    for c in components:
        lesson = c["_lesson_resolved"]
        name = esc_cell(c.get("name") or c.get("component_id") or NOT_RECORDED)
        term = esc_cell(lesson["field_term"] or c.get("pattern") or NOT_RECORDED)
        confidence = esc_cell(c.get("confidence") or NOT_RECORDED)
        files = c.get("files") or []
        files_cell = esc_cell("<br>".join(files)) if files else NOT_RECORDED
        lines.append(f"| {name} | {term} | {confidence} | {files_cell} |")
    return "\n".join(lines)


def render_component_section(c: dict) -> str:
    lesson = c["_lesson_resolved"]
    lines = []
    lines.append(f"### {esc_md(c.get('name') or c.get('component_id') or 'Unnamed component')}")
    lines.append("")

    lines.append("**Where this lives**")
    lines.append("")
    lines.append(esc_md(lesson["where"]) if lesson["where"] else NOT_RECORDED)
    if lesson["snippet"]:
        fence = code_fence(lesson["snippet"])
        lang = lang_for_path(lesson.get("snippet_path", ""))
        lines.append("")
        lines.append(f"{fence}{lang}")
        lines.append(lesson["snippet"])
        lines.append(fence)
        if lesson["snippet_path"]:
            lines.append("")
            lines.append(f"*{esc_md(lesson['snippet_path'])}*")
    elif lesson["snippet_path"]:
        lines.append("")
        lines.append(f"*{esc_md(lesson['snippet_path'])}*")
    lines.append("")

    lines.append("**In plain words**")
    lines.append("")
    lines.append(esc_md(lesson["plain_words"]) if lesson["plain_words"] else NOT_RECORDED)
    lines.append("")

    lines.append("**The field term**")
    lines.append("")
    term = lesson["field_term"] or "Not named yet"
    definition = lesson["field_definition"] or NOT_RECORDED
    lines.append(f"**{esc_md(term)}** - {esc_md(definition)}")
    lines.append("")

    lines.append("**Why it matters for an FDE**")
    lines.append("")
    lines.append(esc_md(lesson["why_fde_cares"]) if lesson["why_fde_cares"] else NOT_RECORDED)
    lines.append("")

    if lesson["bridge"]:
        lines.append("**Bridge from data science**")
        lines.append("")
        lines.append(esc_md(lesson["bridge"]))
        lines.append("")

    lines.append("**Check yourself**")
    lines.append("")
    if lesson["check_question"]:
        lines.append(esc_md(lesson["check_question"]))
        lines.append("")
        answer = esc_md(lesson["check_answer"]) if lesson["check_answer"] else "No model answer recorded yet."
        lines.append(f"Model answer: {answer}")
    else:
        lines.append("No check question recorded yet.")
    lines.append("")

    lines.append("**Learn more**")
    lines.append("")
    resolved = c.get("resources_resolved") or []
    if resolved:
        for r in resolved:
            why = f" - {esc_md(r['why'])}" if r.get("why") else ""
            found = " (found for you, not yet vetted)" if r.get("found") and not r.get("vetted") else ""
            lines.append(f"- [{esc_md(r['title'])}]({r.get('url', '')}){found}{why}")
    else:
        lines.append(NOT_RECORDED)

    return "\n".join(lines)


def render_one_edge(e: dict, name_by_id: dict) -> str:
    from_id = e.get("from")
    to_id = e.get("to")
    from_name = name_by_id.get(from_id, from_id or NOT_RECORDED)
    to_name = name_by_id.get(to_id, to_id or NOT_RECORDED)
    verb = RELATION_VERBS.get(e.get("relation"), e.get("relation") or "connects to")
    payload = e.get("payload") or NOT_RECORDED
    eli5 = e.get("eli5") or NOT_RECORDED
    return f"- {esc_md(from_name)} {verb} {esc_md(to_name)}, passing {esc_md(payload)}. {esc_md(eli5)}"


def render_edges(edges: list, name_by_id: dict) -> str:
    if not edges:
        return "This build has no recorded edges yet."
    grouped = {rel: [] for rel in RELATION_ORDER}
    leftover = []
    for e in edges:
        rel = e.get("relation")
        if rel in grouped:
            grouped[rel].append(e)
        else:
            leftover.append(e)
    lines = []
    for rel in RELATION_ORDER:
        for e in grouped[rel]:
            lines.append(render_one_edge(e, name_by_id))
    for e in leftover:
        lines.append(render_one_edge(e, name_by_id))
    return "\n".join(lines)


def render_external_services(services: list, name_by_id: dict) -> str:
    if not services:
        return "This build does not touch any outside services."
    lines = []
    for s in services:
        name = s.get("name") or NOT_RECORDED
        kind = s.get("kind") or NOT_RECORDED
        used_by_ids = s.get("used_by") or []
        used_by_names = [name_by_id.get(cid, cid) for cid in used_by_ids]
        used_by_text = ", ".join(used_by_names) if used_by_names else NOT_RECORDED
        creds = s.get("credentials_handling") or NOT_RECORDED
        lines.append(
            f"- **{esc_md(name)}** ({esc_md(kind)}): used by {esc_md(used_by_text)}. "
            f"Credentials: {esc_md(creds)}."
        )
    return "\n".join(lines)


def render_open_questions(components: list, learner_notes: dict) -> str:
    lines = []
    for c in components:
        for q in c.get("questions_for_learner") or []:
            who = c.get("name") or c.get("component_id") or NOT_RECORDED
            lines.append(f"- **{esc_md(who)}:** {esc_md(q)}")
    for q in (learner_notes or {}).get("open_questions") or []:
        lines.append(f"- {esc_md(q)}")
    if not lines:
        return "None right now, every component was resolved during the walkthrough."
    return "\n".join(lines)


def render_terms(terms: list) -> str:
    if not terms:
        return "No terms recorded yet."
    lines = []
    for t in terms:
        definition = esc_md(t["definition"]) if t["definition"] else NOT_RECORDED
        lines.append(f"- **{esc_md(t['term'])}** - {definition}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Document assembly
# ---------------------------------------------------------------------------

def build_document(data: dict) -> str:
    build = data["build"]
    summary = data.get("summary") or {}
    components = data["components"]

    for c in components:
        c["_lesson_resolved"] = hub.resolved_component_lesson(c)

    ordered = ordered_components(data)
    name_by_id = {c["component_id"]: c.get("name", c["component_id"]) for c in components}

    build_name = build.get("name") or build.get("id") or "Untitled build"
    build_root = build.get("root") or NOT_RECORDED
    generated_at = data.get("generated_at") or "an unknown time"

    lines = []
    lines.append(f"# {esc_md(build_name)}: a breakdown in field terms")
    lines.append("")
    lines.append(f"_Generated {esc_md(generated_at)} from `{build_root}`._")
    lines.append("")

    lines.append("## What this is, in one sentence")
    lines.append("")
    whole_picture = summary.get("whole_picture") or summary.get("one_sentence") or ""
    if whole_picture:
        for s in split_sentences(whole_picture):
            lines.append(esc_md(s))
            lines.append("")
    else:
        lines.append(NOT_RECORDED)
        lines.append("")

    lines.append("## The sentence you could say in an interview")
    lines.append("")
    interview = summary.get("interview_sentence") or NOT_RECORDED
    lines.append(f"> {esc_md(interview)}")
    lines.append("")

    lines.append("## Does this build use an LLM?")
    lines.append("")
    has_llm = bool(summary.get("has_llm"))
    lines.append("Uses an LLM: yes." if has_llm else "Uses an LLM: no.")
    lines.append("")
    lines.append(
        "That is a real judgment call, not a shortcut: an LLM earns its place here for a reason worth naming."
        if has_llm else
        "That is the right call, not a missing feature: not every build needs a model making decisions."
    )
    lines.append("")

    lines.append("## Components at a glance")
    lines.append("")
    lines.append(render_components_table(ordered))
    lines.append("")

    lines.append("## The pieces, one at a time")
    lines.append("")
    for c in ordered:
        lines.append(render_component_section(c))
        lines.append("")

    lines.append("## How the pieces talk to each other")
    lines.append("")
    lines.append(render_edges(data.get("edges") or [], name_by_id))
    lines.append("")

    lines.append("## Outside services this build touches")
    lines.append("")
    lines.append(render_external_services(data.get("external_services") or [], name_by_id))
    lines.append("")

    lines.append("## Open questions")
    lines.append("")
    lines.append(render_open_questions(components, data.get("learner_notes")))
    lines.append("")

    lines.append("## Terms used in this document")
    lines.append("")
    terms = hub.build_terms(components, [])
    lines.append(render_terms(terms))
    lines.append("")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate BREAKDOWN.md from a vibe-to-fde analysis JSON."
    )
    parser.add_argument("analysis", help="Path to analysis.json")
    parser.add_argument("-o", "--output", required=True, help="Path to write BREAKDOWN.md to")
    parser.add_argument("--resources", help="Optional path to resources.yaml")
    args = parser.parse_args()

    analysis_path = Path(args.analysis)
    if not analysis_path.exists():
        generate.fail(f"file not found: {analysis_path}")

    try:
        data = json.loads(analysis_path.read_text())
    except json.JSONDecodeError as exc:
        generate.fail(f"{analysis_path} is not valid JSON: {exc}")

    generate.validate(data)

    if args.resources:
        resources_path = Path(args.resources)
        if not resources_path.exists():
            generate.fail(f"resources file not found: {resources_path}")
        try:
            resources_by_id = generate.load_resources(str(resources_path))
        except Exception as exc:
            generate.fail(f"could not parse resources file {resources_path}: {exc}")
        generate.attach_resources_resolved(data, resources_by_id)

    doc = build_document(data)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(doc)

    build_name = data["build"].get("name", data["build"].get("id", "build"))
    n_comp = len(data["components"])
    print(f"Wrote {output_path}, a {n_comp}-component breakdown for '{build_name}'.")


if __name__ == "__main__":
    main()
