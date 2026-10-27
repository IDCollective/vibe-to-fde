# Vibe to FDE

A coach that lives inside Claude Code and takes you from "I vibe-coded some things that work" to "I can explain, defend, and extend what I built the way a Forward Deployed Engineer does."

You point it at a build you already made. It reads the code, tells you in plain language what each piece is actually doing, names it the way the field names it, draws you a clickable map, finds the gaps, and helps you turn it into a portfolio piece. Then it walks you through three new projects. Every explanation starts at ELI5 and only moves on once you can explain the idea back in your own words.

## What is an FDE, in one paragraph

A Forward Deployed Engineer is an engineer who sits with a customer, understands their messy real-world problem, and builds a working system for it fast, often with AI in the loop. The job needs three things a data scientist often has not practiced yet: designing systems (not just models), making AI behavior reliable (not just impressive), and explaining decisions to people who will run the thing after you leave. This plugin drills all three using your own code as the textbook.

## Install (5 minutes)

New to terminals or Claude Code? Read GETTING_STARTED.md first.

You need [Claude Code](https://code.claude.com) installed and logged in.

This repo can be public or private. Either way, pick one of two ways in:

**Option A, install as a plugin (recommended).** If the repo is private, its owner adds you as a collaborator first, and `gh auth login` or your SSH key needs to work so Claude Code can reach it. In any terminal:

```
claude
/plugin marketplace add dominiquecharlie/vibe-to-fde
/plugin install vibe-to-fde@vibe-to-fde
```

**Option B, run from a local clone, no install.** Clone the repo yourself, then point Claude Code at the folder directly:

```
claude --plugin-dir path/to/vibe-to-fde
```

Either way, open Claude Code inside the folder of a build you want to work on (or an empty folder, and the coach will clone your build for you):

```
cd path/to/your/build
claude
/vibe-to-fde:start
```

**What this plugin sends where.** Your code is read by Claude Code on your machine and sent to Anthropic's API as part of the conversation, the same as any Claude Code session. Nothing is sent anywhere else. The plugin never commits, pushes, or deletes; it only adds files under `.fde/` and `docs/`.

**Requirements.** Claude Code. Python 3.9 or newer, for the visualizer that draws the map. Node only if the build you are analyzing is itself a JavaScript project; the plugin does not need Node to run.

## The commands

| Command | What it does, in plain words |
| --- | --- |
| `/vibe-to-fde:start` | Asks you a few easy questions, one at a time, about the build you want to work on. Only the location of the code is required. |
| `/vibe-to-fde:analyze <build>` | Reads your code, names every piece in field terms (with the ELI5 first), opens a learning page at `docs/<build>/index.html` (a card tour of every piece with the real code, plain words, the field term, and a self-check), and walks you through it card by card while you answer in the terminal. |
| `/vibe-to-fde:explain <thing>` | Explains one box on the map or one term (say, "harness" or "ReAct") using your own code, a data science bridge, and two or three vetted videos or repos. |
| `/vibe-to-fde:review <folder or describe>` | Bring back anything you built, anywhere, at any stage (a work project, a weekend build) and get a whole-project design review with the entire library applied at once: what you built in field terms and as a graph, what is already right, what to change ranked by impact with how to measure it, the retrieval pipeline stage by stage, the system design trade-offs, and the two sentences for your manager. Then ask anything about it, in any words, and turn chosen changes into a short build plan with the same per-step review loop. Say `describe` if you cannot share the code. |
| `/vibe-to-fde:next` | Tells you where you are and what to run next. Always safe. |
| `/vibe-to-fde:interview [fde \| fundamentals \| all \| <term>]` | A mock FDE interview, anytime. Questions come from your own code, the questions you have been asking the coach, the two-minute topics, and a data science refresher (Python, stats, ML, SQL). One question at a time, judged against the four answer rules, with teaching into any gap. The same interviewer runs the short gate at the end of each phase. |
| `/vibe-to-fde:gaps <build>` | Audits the build for the things FDEs check first: harness, loops, evals, observability, safety, release. Explains each gap ELI5, proposes the smallest fix, and coaches you through fixing it and measuring it. |
| `/vibe-to-fde:portfolio <build>` | Turns the analyzed, gap-fixed build into a package a hiring manager recognizes: README, ARCHITECTURE with a diagram, DECISIONS, EVALS, and a 3-minute DEMO script you rehearse. |
| `/vibe-to-fde:project <system-design \| hybrid-rag \| capstone>` | Walks you through building a portfolio project on a track: system-design, hybrid-rag, or capstone. Learn from vetted resources, design a one-page spec together, build it step by step with checkpoints while you write the code in your own tools, then close with interview prep. |

## The curriculum

Phase 0, intake. Phase 1, break down each existing build in field terms and understand every piece. Phase 2, find the gaps: harness tactics, evals, loop engineering. Phase 3, portfolio write-up. Phase 4, Project 1: system design. Phase 5, Project 2: hybrid RAG with evals and loop engineering built in. Phase 6, Project 3: whatever you want to build, chosen together.

Each project phase follows the same shape: why it matters for forward deployment (bridged from what you know as a data scientist), curated videos and repos to learn from, a design session that ends in a one-page spec, step-by-step build instructions with checkpoints, and an interview-prep video to close.

## How it is built

The plugin is a set of Claude Code commands, subagents, and skills. `COACH.md` holds the ten coaching rules every part follows and is injected at the start of each session. `skills/agent-design-patterns` is the taxonomy used to name what your code is doing. `skills/fde-field-glossary` defines the vocabulary. `skills/coding-agents-well` and `skills/shaping-the-build` teach the two Skills Map areas the code itself cannot: directing a coding agent on purpose, and deciding what to build at all. `skills/learning-resources/resources.yaml` is the vetted list of videos and repos (nothing gets recommended that is not in there or found live and cited). When the catalog has no video for a card, the `video-finder` subagent searches the web for one, confirms it is real against YouTube, labels it "Found for you, not yet vetted" on the hub, and logs it to `.fde/found-resources.yaml` so it can be promoted into the catalog after someone watches it. `visualizer/hub.py` turns the analysis into the learning page (map, lesson cards, gaps, portfolio, terms) with no dependencies beyond Python; `visualizer/generate.py` draws the standalone map and `breakdown.py` and `gapsdoc.py` render the markdown documents from the same JSON. `visualizer/mermaid.py` turns the same analysis into a Mermaid flowchart that GitHub renders on its own, for pasting into a README, a pull request, or the ARCHITECTURE doc. `models.json` decides which Claude model runs each job, cheaper models for reading and explaining, the strongest only for classification and auditing.

Your progress lives in your own project, under `.fde/`. Nothing is sent anywhere except to Claude.

## Try it on the toy

`examples/price-alert-toy` is a small, deliberately vibe-coded price alerting script with a ready-made analysis. To see what a map looks like without analyzing anything:

```
python3 visualizer/generate.py examples/price-alert-toy/.fde/analysis/price-alerts.json \
  -o /tmp/map.html --resources skills/learning-resources/resources.yaml
```

Open `/tmp/map.html` in a browser and click any box.

### Sharing your map

Once `/vibe-to-fde:analyze` has drawn `docs/<id>/map.html`, the cheapest honest way to turn it into a public link, no extra service or account, is GitHub Pages.

ELI5: GitHub Pages just means GitHub agreeing to serve files already in your repo as web pages, at a free address. Since the map is already a real file in your build's repo, making it public is a settings change, not a build step.

1. Commit `docs/` to the build's GitHub repo and push it.
2. On GitHub, go to Settings, then Pages, then choose "Deploy from a branch," pick `main` and the root folder, and save.
3. Within a minute or two, the map is live at `https://<user>.github.io/<repo>/docs/<id>/map.html`.

The map is self-contained, so nothing else needs to be hosted for the link to work. One thing worth knowing: turning on Pages for a private repo still produces a public link; anyone who has the exact URL can open it even though the repo itself stays private. That is usually fine for a portfolio piece meant to be shared, just choose it on purpose.

## Credits

The Core 5 grouping and the four answer rules used throughout the coaching and portfolio flows come from Bashiri Smith ([baswe.ai](https://baswe.ai)). The workflow-versus-agent framing follows Anthropic's [Building Effective Agents](https://www.anthropic.com/research/building-effective-agents). The system design track draws on the [System Design Primer](https://github.com/donnemartin/system-design-primer). The "See it in real code" examples beside every pattern, and several of the worked examples in the gaps audit, point at folders of the [AI Engineering Hub](https://github.com/patchy631/ai-engineering-hub) by Akshay Pachaar and the Daily Dose of Data Science team (MIT), whose roadmap also anchors the plugin's where-to-start advice. The resource catalog in `skills/learning-resources/resources.yaml` links out to the creators whose videos, articles, and repos it recommends; nothing from any of them is reproduced here, only cited and linked.

## Contributing

Want to add a pattern, fix a rough edge, or improve a coaching flow? See `CONTRIBUTING.md`.

## Status

This is an early release, tested end to end on two example builds (`examples/price-alert-toy` and `examples/speedtest-toy`). It has not yet been run against a wide range of real builds. If you try it on your own, feedback on what confused you or broke is exactly what shapes the next version, more useful than praise.

The plugin manifest links to this repository at https://github.com/dominiquecharlie/vibe-to-fde.

## License

MIT. See `LICENSE`.
