#!/usr/bin/env python3
"""
gapsdoc.py - turns a vibe-to-fde gap audit JSON into GAPS.md, the
plain-markdown version of the same lesson content hub.py renders as HTML.

Usage:
    python3 gapsdoc.py <root>/.fde/analysis/<id>.gaps.json -o <root>/docs/<id>/GAPS.md
    python3 gapsdoc.py <root>/.fde/analysis/<id>.gaps.json -o <root>/docs/<id>/GAPS.md \\
        --resources skills/learning-resources/resources.yaml

Standard library only: argparse, json, re, sys, pathlib. No third-party
packages. Nothing here is invented: every sentence traces back to a field
in the gaps JSON, and a missing field is written out plainly as
"Not recorded yet." instead of being guessed at.

Reuses generate.py's resources.yaml loader and hub.py's gaps-JSON loader,
lesson-fallback and terms-glossary logic, rather than duplicating them; see
the imports below. Nothing here is imported by generate.py or hub.py, so
their own behavior is unchanged.
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate  # noqa: E402  (reuse fail, load_resources)
import hub  # noqa: E402  (reuse load_gaps, resolved_gap_lesson, build_terms, attach_resources_resolved_list)


# ---------------------------------------------------------------------------
# Markdown-safe escaping, matching breakdown.py's rules exactly so the two
# documents read the same way.
# ---------------------------------------------------------------------------

def esc_md(text) -> str:
    if text is None:
        return ""
    s = str(text)
    s = s.replace("\\", "\\\\")
    for ch in ("`", "*", "_", "[", "]"):
        s = s.replace(ch, "\\" + ch)
    s = re.sub(r"^(\s*)([-+#>])", r"\1\\\2", s)
    s = re.sub(r"^(\s*)(\d+)\.", r"\1\2\\.", s)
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
    longest = 0
    run = 0
    for ch in snippet:
        if ch == "`":
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return "`" * max(3, longest + 1)


NOT_RECORDED = "Not recorded yet."
ALL_LLM_SECTIONS = ["harness", "loop", "evals", "observability", "safety", "release"]
SEVERITY_ORDER = ["critical", "high", "medium", "low"]


# ---------------------------------------------------------------------------
# Section renderers
# ---------------------------------------------------------------------------

def render_applicable_note(gaps_data: dict) -> str:
    has_llm = bool(gaps_data.get("has_llm"))
    applicable = gaps_data.get("applicable_sections") or []
    applicable_line = ", ".join(applicable) if applicable else NOT_RECORDED

    if has_llm:
        return f"This audit covers: {esc_md(applicable_line)}."

    skipped = [s for s in ALL_LLM_SECTIONS if s not in applicable]
    skipped_line = ", ".join(skipped) if skipped else "none"
    return (
        f"This audit covers: {esc_md(applicable_line)}. "
        f"Skipped on purpose because this build has no LLM: {esc_md(skipped_line)}. "
        "That is a legitimate design, not a lesser one, and being able to say why out loud "
        "is worth practicing."
    )


def render_strengths(strengths: list) -> str:
    if not strengths:
        return NOT_RECORDED
    blocks = []
    for s in strengths:
        title = s.get("title") or "Untitled strength"
        evidence = ", ".join(s.get("evidence") or []) or NOT_RECORDED
        why = s.get("why_it_is_credible") or NOT_RECORDED
        blocks.append(
            f"### {esc_md(title)}\n\n"
            f"{esc_md(evidence)}\n\n"
            f"Why this is credible: {esc_md(why)}"
        )
    return "\n\n".join(blocks)


def render_severity_table(gaps_data: dict) -> str:
    counts = (gaps_data.get("summary") or {}).get("counts_by_severity") or {}
    if not counts:
        counts = {}
        for g in gaps_data.get("gaps") or []:
            sev = g.get("severity", "unknown")
            counts[sev] = counts.get(sev, 0) + 1
    lines = ["| Severity | Count |", "| --- | --- |"]
    for sev in SEVERITY_ORDER:
        lines.append(f"| {sev.capitalize()} | {counts.get(sev, 0)} |")
    return "\n".join(lines)


def render_gap_section(g: dict) -> str:
    lesson = g["_lesson_resolved"]
    severity = (g.get("severity") or "unknown").capitalize()
    status = (g.get("status") or "unknown").capitalize()
    title = g.get("title") or g.get("gap_id") or "Untitled gap"

    lines = []
    lines.append(f"### [{esc_md(severity)} | {esc_md(status)}] {esc_md(title)}")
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

    lines.append("**Why it matters here**")
    lines.append("")
    lines.append(esc_md(lesson["why_it_matters_here"]) if lesson["why_it_matters_here"] else NOT_RECORDED)
    lines.append("")

    lines.append("**The smallest fix**")
    lines.append("")
    lines.append(esc_md(lesson["smallest_fix"]) if lesson["smallest_fix"] else NOT_RECORDED)
    lines.append("")

    lines.append("**How you'll know it worked**")
    lines.append("")
    lines.append(esc_md(lesson["how_to_measure"]) if lesson["how_to_measure"] else NOT_RECORDED)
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
    resolved = g.get("resources_resolved") or []
    if resolved:
        for r in resolved:
            why = f" - {esc_md(r['why'])}" if r.get("why") else ""
            found = " (found for you, not yet vetted)" if r.get("found") and not r.get("vetted") else ""
            lines.append(f"- [{esc_md(r['title'])}]({r.get('url', '')}){found}{why}")
    else:
        lines.append(NOT_RECORDED)
    lines.append("")

    lines.append("**Status and learner notes**")
    lines.append("")
    status_line = f"Status: {esc_md(status)}."
    notes = g.get("learner_notes")
    if notes:
        status_line += f" Notes: {esc_md(notes)}"
    lines.append(status_line)

    return "\n".join(lines)


def render_skipped(gaps: list) -> str:
    skipped = [g for g in gaps if g.get("status") == "skipped"]
    if not skipped:
        return "None yet, every critical and high gap here was fixed or is still open."
    lines = []
    for g in skipped:
        title = g.get("title") or g.get("gap_id") or "Untitled gap"
        severity = (g.get("severity") or "unknown").capitalize()
        notes = g.get("learner_notes") or NOT_RECORDED
        lines.append(f"- **{esc_md(title)}** ({esc_md(severity)}): {esc_md(notes)}")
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

def build_document(gaps_data: dict) -> str:
    gaps = gaps_data.get("gaps") or []
    for g in gaps:
        g["_lesson_resolved"] = hub.resolved_gap_lesson(g)

    build_id = gaps_data.get("build_id") or "Untitled build"
    generated_at = gaps_data.get("generated_at") or "an unknown time"
    summary = gaps_data.get("summary") or {}

    lines = []
    lines.append(f"# {esc_md(build_id)}: the gap audit")
    lines.append("")
    lines.append(f"_Generated {esc_md(generated_at)}._")
    lines.append("")

    lines.append("## What this audit found, in one sentence")
    lines.append("")
    lines.append(esc_md(summary.get("one_sentence")) if summary.get("one_sentence") else NOT_RECORDED)
    lines.append("")

    lines.append("## Does this build use an LLM?")
    lines.append("")
    has_llm = bool(gaps_data.get("has_llm"))
    lines.append("Uses an LLM: yes." if has_llm else "Uses an LLM: no.")
    lines.append("")
    lines.append(render_applicable_note(gaps_data))
    lines.append("")

    lines.append("## What this build already does right")
    lines.append("")
    lines.append(render_strengths(gaps_data.get("strengths") or []))
    lines.append("")

    lines.append("## Gaps by severity")
    lines.append("")
    lines.append(render_severity_table(gaps_data))
    lines.append("")

    lines.append("## The gaps, in the order to fix them")
    lines.append("")
    if gaps:
        for g in gaps:
            lines.append(render_gap_section(g))
            lines.append("")
    else:
        lines.append("None recorded yet.")
        lines.append("")

    lines.append("## Skipped on purpose")
    lines.append("")
    lines.append(render_skipped(gaps))
    lines.append("")

    lines.append("## Terms used in this document")
    lines.append("")
    terms = hub.build_terms([], gaps)
    lines.append(render_terms(terms))
    lines.append("")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate GAPS.md from a vibe-to-fde gap audit JSON."
    )
    parser.add_argument("gaps", help="Path to <id>.gaps.json")
    parser.add_argument("-o", "--output", required=True, help="Path to write GAPS.md to")
    parser.add_argument("--resources", help="Optional path to resources.yaml")
    args = parser.parse_args()

    gaps_path = Path(args.gaps)
    if not gaps_path.exists():
        generate.fail(f"file not found: {gaps_path}")

    gaps_data = hub.load_gaps(str(gaps_path))

    if args.resources:
        resources_path = Path(args.resources)
        if not resources_path.exists():
            generate.fail(f"resources file not found: {resources_path}")
        try:
            resources_by_id = generate.load_resources(str(resources_path))
        except Exception as exc:
            generate.fail(f"could not parse resources file {resources_path}: {exc}")
        hub.attach_resources_resolved_list(gaps_data["gaps"], resources_by_id)

    doc = build_document(gaps_data)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(doc)

    n_gap = len(gaps_data.get("gaps") or [])
    print(f"Wrote {output_path}, a {n_gap}-gap audit for '{gaps_data.get('build_id', 'build')}'.")


if __name__ == "__main__":
    main()
