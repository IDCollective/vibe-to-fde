# Vibe to FDE

A coach that lives inside Claude Code and takes you from "I vibe-coded some things that work" to "I can explain, defend, and extend what I built the way a Forward Deployed Engineer does."

You point it at a build you already made. It reads the code, tells you in plain language what each piece is actually doing, names it the way the field names it, draws you a clickable map, finds the gaps, and helps you turn it into a portfolio piece. Then it walks you through three new projects. Every explanation starts at ELI5 and only moves on once you can explain the idea back in your own words.

## What is an FDE, in one paragraph

A Forward Deployed Engineer is an engineer who sits with a customer, understands their messy real-world problem, and builds a working system for it fast, often with AI in the loop. The job needs three things a data scientist often has not practiced yet: designing systems (not just models), making AI behavior reliable (not just impressive), and explaining decisions to people who will run the thing after you leave. This plugin drills all three using your own code as the textbook.

## Install (5 minutes)

New to terminals or Claude Code? Read GETTING_STARTED.md first.

You need [Claude Code](https://code.claude.com) installed and logged in.

1. Get access to this repository on GitHub (it is private for now; the owner adds you as a collaborator). Make sure `gh auth login` or your SSH key works so Claude Code can clone it.
2. In any terminal, run Claude Code and add this repo as a plugin source, then install:

```
claude
/plugin marketplace add <github-owner>/vibe-to-fde
/plugin install vibe-to-fde@vibe-to-fde
```

3. Open Claude Code inside the folder of a build you want to work on (or an empty folder, and the coach will clone your build for you):

```
cd path/to/your/build
claude
/vibe-to-fde:start
```

If you would rather run it straight from a local clone without installing, use `claude --plugin-dir path/to/vibe-to-fde`.

## The commands

| Command | What it does, in plain words |
| --- | --- |
| `/vibe-to-fde:start` | Asks you a few easy questions, one at a time, about the build you want to work on. Only the location of the code is required. |
| `/vibe-to-fde:analyze <build>` | Reads your code, names every piece in field terms (with the ELI5 first), draws a clickable map at `docs/<build>/map.html`, writes `docs/<build>/BREAKDOWN.md`, walks you through it, and checks you understood. |
| `/vibe-to-fde:explain <thing>` | Explains one box on the map or one term (say, "harness" or "ReAct") using your own code, a data science bridge, and two or three vetted videos or repos. |
| `/vibe-to-fde:next` | Tells you where you are and what to run next. Always safe. |
| `/vibe-to-fde:gaps <build>` | Audits the build for the things FDEs check first: harness, loops, evals, observability, safety, release. Explains each gap ELI5, proposes the smallest fix, and coaches you through fixing it and measuring it. |
| `/vibe-to-fde:portfolio <build>` | Turns the analyzed, gap-fixed build into a package a hiring manager recognizes: README, ARCHITECTURE with a diagram, DECISIONS, EVALS, and a 3-minute DEMO script you rehearse. |
| `/vibe-to-fde:project <system-design \| hybrid-rag \| capstone>` | Walks you through building a portfolio project on a track: system-design, hybrid-rag, or capstone. Learn from vetted resources, design a one-page spec together, build it step by step with checkpoints while you write the code in your own tools, then close with interview prep. |

## The curriculum

Phase 0, intake. Phase 1, break down each existing build in field terms and understand every piece. Phase 2, find the gaps: harness tactics, evals, loop engineering. Phase 3, portfolio write-up. Phase 4, Project 1: system design. Phase 5, Project 2: hybrid RAG with evals and loop engineering built in. Phase 6, Project 3: whatever you want to build, chosen together.

Each project phase follows the same shape: why it matters for forward deployment (bridged from what you know as a data scientist), curated videos and repos to learn from, a design session that ends in a one-page spec, step-by-step build instructions with checkpoints, and an interview-prep video to close.

## How it is built

The plugin is a set of Claude Code commands, subagents, and skills. `COACH.md` holds the ten coaching rules every part follows and is injected at the start of each session. `skills/agent-design-patterns` is the taxonomy used to name what your code is doing. `skills/fde-field-glossary` defines the vocabulary. `skills/learning-resources/resources.yaml` is the vetted list of videos and repos (nothing gets recommended that is not in there or found live and cited). `visualizer/generate.py` turns the analysis into the clickable map with no dependencies beyond Python. `visualizer/mermaid.py` turns the same analysis into a Mermaid flowchart that GitHub renders on its own, for pasting into a README, a pull request, or the ARCHITECTURE doc. `models.json` decides which Claude model runs each job, cheaper models for reading and explaining, the strongest only for classification and auditing.

Your progress lives in your own project, under `.fde/`. Nothing is sent anywhere except to Claude.

## Try it on the toy

`examples/price-alert-toy` is a small, deliberately vibe-coded price alerting script with a ready-made analysis. To see what a map looks like without analyzing anything:

```
python3 visualizer/generate.py examples/price-alert-toy/.fde/analysis/price-alerts.json \
  -o /tmp/map.html --resources skills/learning-resources/resources.yaml
```

Open `/tmp/map.html` in a browser and click any box.

## License

MIT. See `LICENSE`.
