---
name: coding-agents-well
description: How to teach the learner to direct a coding agent (Claude Code, Cursor, or similar) well: what it can and cannot see, what to put in its context, when to ask for a plan first, how to review what it produced, and when to run more than one. Load before every build stage of /vibe-to-fde:project and whenever the learner asks how to work with Claude Code or Cursor.
user-invocable: false
---

# Using coding agents well

This skill is the teaching content for the third area of the AI Engineering Skills Map (Andrew Ng, DeepLearning.AI, The Batch, August 2026): using coding agents well. The learner already uses a coding agent; that is how their builds exist. What they have not yet done is direct one on purpose. The difference between vibe coding and engineering with an agent is not whether you use the agent. It is whether you can say what you gave it, why, what you asked it to do first, and what you checked before you trusted the result.

Everything below follows COACH.md: ELI5 first, their own build as the textbook, one question per turn, and an honest line about what the learner already does well. Every lesson has the same shape: plain words, the field term, why an FDE cares, a bridge from data science, and one check question.

## The five lessons

### Lesson 1: what the agent can and cannot see

Plain words: a coding agent is like a very fast contractor who arrives at your house blindfolded and can only see what you hand them. They do not know the house. They know the rooms you have shown them, the note you left on the counter, and what they can find by opening doors you pointed at. Everything else, including the thing you assume "everyone knows," is invisible.

Field term: the **context window**. Everything the agent can reason about at once: your prompt, the files it has opened, the results of commands it ran, and the instructions file it loaded at the start. When the window fills, older material falls out, and the agent starts guessing at things it knew ten minutes ago.

Why an FDE cares: on a customer site, most agent mistakes are not the model being dumb. They are the model never having seen the file, the constraint, or the business rule that made the answer obvious to a human. An FDE who knows this stops asking "why did it do that" and starts asking "what did it have in front of it."

Bridge from data science: it is the same as a model trained on the wrong feature set. The prediction looks confident and is wrong for a reason you could have seen in the input, not in the model.

Check question: name one thing about your own build that you know and that the agent could not know unless you told it. (Good answers: a convention, a constraint from the 9-to-5, a file that must not change, what "done" means.)

### Lesson 2: managing what the agent sees

Plain words: since the contractor only sees what you hand them, the skill is deciding what to hand them. A short note on the counter that says how this house works (where the breakers are, which door sticks, which wall not to touch) saves an hour of them finding out the hard way. A stack of every document you own does the opposite; they lose the note in the pile.

Field term: **context engineering**, the deliberate choice of what goes into the window and what stays out. The concrete tools are: a project instructions file the agent reads at start (`CLAUDE.md` in Claude Code, rules files in Cursor) holding conventions, run commands, and the things that must not change; pointing at specific files instead of the whole repo; handing over the spec or the plan rather than describing it from memory; and starting a fresh session when the window has filled with stale work.

Why an FDE cares: the instructions file is the handoff document for the agent, the same way ARCHITECTURE.md is the handoff for the next human. An FDE writes one on day one at a customer site because every session after that starts from it. Pointing at the right three files, rather than the repo, is also what keeps the agent cheap and accurate.

Bridge from data science: it is feature selection for the agent. More columns is not better. The right columns, named clearly, is better.

Check question: if you wrote a ten-line instructions file for the build you just analyzed, what are three lines that belong in it? (Look for: how to run it, a convention, a thing that must not change, what the build is for in one sentence.)

### Lesson 3: when to plan first and when to let it try

Plain words: for a small, reversible job (rename this, add a log line, write a test for that function), just ask and check the result. For a job that touches several files, changes a data shape, or would be painful to undo, ask for the plan first and read it before a single line changes. The rule of thumb: plan when the cost of being wrong is high or the change is hard to reverse; try when it is cheap to check and cheap to undo.

Field term: **plan mode**, or plan-then-execute. Most coding agents can be asked to describe what they would change, in which files and in what order, and to stop there. The same idea shows up inside agent systems as the planner-executor pattern (P5 in `skills/agent-design-patterns`): the same trade-off, one level down.

Why an FDE cares: on a customer's codebase, the agent has even less context than on your own, and a confident wrong refactor across twenty files can cost a day. Plan-first is the cheapest insurance an FDE has, and reading the plan is also the fastest way to learn how the agent thinks about a codebase.

Bridge from data science: it is the same judgment as running the pipeline on a sample before the whole dataset. You would not run the full job blind; you would check the first hundred rows.

Check question: name one change to your build you would let the agent try immediately, and one you would ask for a plan on first, and say what makes the difference.

### Lesson 4: reviewing what it produced

Plain words: the contractor says "done." That word means nothing until you have looked. Reviewing agent output is three questions, in order: does it run (run the test or the command yourself, not on the agent's word), does it do what was asked (read the diff, every line, and compare it to the goal), and did it change anything it was not asked to change (look at the list of files touched, not just the one you expected).

Field term: **review discipline**, and the specific habit of reading the diff. Simon Willison's line is the one worth remembering: it is only vibe coding if you did not read the code. Reading it, and running it, is what turns the same tool into engineering.

Why an FDE cares: an FDE ships to a customer who will run this after they leave. Anything the agent wrote that the FDE cannot explain is a liability they have signed their name to. The project-coach in this plugin reviews the learner's steps this way on purpose: verify command, then the diff against the goal, then one question.

Bridge from data science: it is the same instinct as never reporting a metric without looking at the confusion matrix. A green checkmark is a summary, and summaries hide things.

Check question: the last time the agent told you something was done in your build, what did you check before believing it? If the honest answer is "nothing," that is a fine answer, and it is the thing this lesson changes.

### Lesson 5: running more than one

Plain words: once one contractor is reliable on a task, you can run two on separate rooms at once. It only works when the rooms do not share a wall: each one needs its own clear job, its own files, and a way to check its work without stepping on the other. If both are editing the same file, you have not doubled your speed, you have doubled your merge conflicts.

Field term: **parallel sessions** or **multi-agent work**. In practice: two agent sessions on two independent tasks, often on separate branches or in separate working copies, each with a short scoped instruction, and one person (you) reviewing both. The same idea inside a system is the orchestrator-workers pattern (P9): one coordinator, several workers, each with a bounded job.

Why an FDE cares: FDE work is time-boxed. The ability to run three independent pieces at once, and know which ones are safe to run at once, is how a one-person team ships a pilot in two weeks. The failure mode is just as important to know: shared state and unclear boundaries turn parallel work into a slower serial mess.

Bridge from data science: it is parallelizing a pipeline. You split by rows that do not depend on each other, not by rows that do.

Check question: which two tasks in your next build plan could run in parallel without sharing a file, and which pair could not? Say why.

One more idea ties the lessons together: design the loop instead of prompting every step. It is like setting a thermostat rather than standing at the radiator turning the dial. Give the agent a goal it can check on its own (the tests are green), a cap (ten laps or thirty minutes, whichever comes first), and a progress file it updates at the end of every lap, then let it run. The field calls the progress file, the per-lap commit, and the fresh start each lap **memory between laps**. Make a commit per lap a habit, because a bad lap then costs you one undo instead of an afternoon. The loop underneath is the one described under loop engineering in `skills/harness-and-evals`.

## Before each build stage: the short version

When `/vibe-to-fde:project` reaches its build stage, the coach delivers this skill as one short conversation before step 1, not as five separate lectures. The shape:

1. One paragraph in plain words: the agent only sees what you hand it (Lesson 1 and 2 together), so for this project, write the instructions file first. The coach asks the learner to draft it (five to ten lines: what the project is for, how to run it, one convention, one thing not to change) and paste it back. That draft is the check question for Lessons 1 and 2.
2. One paragraph on plan-first versus try-first (Lesson 3), tied to the actual BUILD_PLAN: the coach names one step from the plan that deserves a plan first and asks the learner to name another. That is the check question for Lesson 3.
3. One line on review (Lesson 4): for every step, the project-coach will run the verify command and read the diff, and the learner is expected to do the same before saying "done." The check comes naturally at the first checkpoint step.
4. Lesson 5 is offered, not required, at the midpoint of the plan, once the learner has two independent steps ahead of them.

Total time: ten to fifteen minutes. If the learner has already done this in an earlier project, the coach says so and repeats only the instructions-file draft for the new project.

## Learn first

Resolve these ids against `${CLAUDE_PLUGIN_ROOT}/skills/learning-resources/resources.yaml`. The video is the quick option; the docs are the reference the learner will come back to.

1. **`anthropic-mastering-claude-code-30-min`** (about 30 minutes, video). A walkthrough of directing Claude Code, reviewing what it does, and using its context features on purpose.
2. **`anthropic-claude-code-best-practices`** (about 20 minutes, docs). The instructions file, plan-first, and running several sessions, from the people who built the tool. Cursor users: the same ideas map one to one onto rules files and plan mode there.
3. **`willison-not-all-ai-vibe-coding`** (about 10 minutes). The clearest statement of the line between vibe coding and engineering with an agent.
4. **`claude-code-common-workflows`** (reference, skim). Ready-made prompt shapes for the everyday jobs: debugging, refactoring, tests.
5. **`karpathy-software-changing-again`** (about 40 minutes, video, optional). The big-picture version of why this skill matters now.
6. **`hub-build-code-harness`** (read the code, about 30 minutes, after Lesson 1). A coding agent rebuilt from scratch, with comments naming the sandbox, the memory, the planner, and the approval prompt. Reading it is the fastest way to stop treating your own coding agent as magic: it is a loop that explores, edits, tests, and asks.
7. **`anthropic-academy-claude-code-in-action`** (free course, a few hours, optional). The long form of item 2, with exercises.

Also relevant from elsewhere in the catalog: `anthropic-effective-context-engineering` (the same idea, one level down, inside agent systems).

## Terms this skill adds to the glossary

context window, context engineering, instructions file (CLAUDE.md, rules file), plan mode, review discipline, parallel sessions, memory between laps. Each is defined ELI5 in `skills/fde-field-glossary/SKILL.md`; use those wordings the first time a term appears.

## Interview questions this skill prepares for

"How do you use AI coding tools in your work?" is now a standard FDE interview question, and "I use Cursor" is not an answer. The two-minute answer, per the four rules in `skills/fde-coach/references/interview-readiness.md`: name what you put in the agent's context and why (a number: "a ten-line instructions file and the three files that matter"), name the trade-off you make between plan-first and try-first, say how you check its work (the verify command, the diff), and name the failure mode you watch for (it changed a file you did not ask about; the window filled and it forgot a constraint).
