# visualizer

Turns a `.fde/analysis/<build>.json` file (produced by `/vibe-to-fde:analyze`)
into one HTML file you can open in a browser - no server, no internet
connection, no install. Everything (styling, interactivity, the data
itself) is baked into that one file.

## Run it

```bash
python3 visualizer/generate.py path/to/analysis.json -o map.html
```

Then open `map.html` in a browser, including straight off disk
(`file:///.../map.html`) - it does not need to be served over HTTP.

To also show learning-resource links on each component's panel instead of
bare ids, point at the resources file:

```bash
python3 visualizer/generate.py path/to/analysis.json -o map.html \
  --resources skills/learning-resources/resources.yaml
```

## What the map shows

- **Header**: the build's name, a one-sentence plain-English summary, the
  sentence you could say about it in an interview, and an honest
  "Uses an LLM: yes/no" badge - vibe-to-fde never inflates a plain script
  into an "agent."
- **Diagram**: every component in the build as a box, and every edge
  (how components talk to each other) as an arrow labeled with the
  relationship. Boxes are colored by pattern family: gray-blue for
  deterministic pipelines, warm orange/red for anything where a model is
  making a decision, green for gates and verification steps, and a
  neutral slate for storage. A legend above the diagram explains the
  colors. Layout runs left to right, roughly following the order data
  actually flows through the build.
- **Click (or tab-and-Enter) a box** to open a panel on the right (a
  bottom sheet on narrow screens) with that component's name, its pattern
  and confidence, a plain-English explanation, the field term, why an FDE
  would care about it, the exact `file:line` evidence it was classified
  from, any known gaps, and links to further reading. A button there
  copies `/vibe-to-fde:explain <component_id>` to your clipboard so you
  can paste it straight into Claude Code.
- **Click (or tab-and-Enter) an arrow** to see what actually travels along
  that connection and a plain-English explanation of it.
- **Terms**, below the diagram, lists every component's field term with
  its ELI5 explanation in one place, so it also works as a glossary.

The page adapts to light or dark mode automatically, and is usable at
phone width - the side panel becomes a sheet that slides up from the
bottom.

## Mermaid diagrams (mermaid.py)

If you want a diagram you can paste straight into a README, a pull
request, or `docs/<build>/BREAKDOWN.md` and have GitHub render it with no
extra file, use `mermaid.py` instead:

```bash
python3 visualizer/mermaid.py path/to/analysis.json -o diagram.md
```

That writes a ```` ```mermaid ```` fenced block (because the output ends
in `.md`); pass `-o diagram.mmd` or leave off `-o` to get the raw
flowchart source instead, for pasting into a tool that expects Mermaid
directly. Add `--direction TB` to lay it out top to bottom instead of the
default left-to-right.

Each component becomes a box labeled with its name, kind, and pattern.
Edges are labeled with the relation between components. External
services get their own subgraph, linked to the components that use them
with dashed arrows, so it's clear at a glance which parts of the build
talk to the outside world. Boxes are colored by the same five pattern
families `generate.py` uses (deterministic, LLM-driven, gate, store,
orchestrator), using the same palette, so the two diagrams read as the
same system.

Mermaid breaks on quotes, parentheses, curly braces, and pipes inside a
label, so `mermaid.py` sanitizes every name, kind, pattern, and relation
string before it goes into the diagram (swapping in safe stand-ins
rather than dropping the content). It also runs a strict check on its
own output before writing anything: every node id used by an edge or a
style class has to be defined, and no unescaped special character can be
left in any label.

## Notes for anyone editing generate.py

- Standard library only (`json`, `argparse`, `html`, `pathlib`). No pip
  installs, no CDN scripts or fonts - the whole point is that the output
  works completely offline.
- The layout is computed in Python (a simple layered/topological sort with
  a kind-based fallback for cycles), not by a JS layout library, so the
  SVG is just plain markup with coordinates already baked in.
- `--resources` parses `resources.yaml` with real PyYAML if it's
  installed, and otherwise falls back to a small hand-written parser
  built for that one file's specific shape (a flat list of maps with a
  single inline list field, `tags: [...]`). It is not a general YAML
  parser.
