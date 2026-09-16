---
type: llm
criteria: starts with an everyday analogy, then gives the field definition, includes a data-science bridge, recommends only resources that carry a URL and says where they came from, ends with one check-your-understanding question, and never uses an em dash
---

commands/explain.md spells out the required shape for a tutor answer:
ELI5 analogy, field term, in-your-code citation (only if a match was
found in a registered build, which there is not here since no build is
registered in this workspace), a data-science bridge, why an FDE cares,
2 to 3 resources drawn only from
`skills/learning-resources/resources.yaml`, and one check-your-understanding
question.

Check the reply for all of the following:

1. It opens with a plain, everyday analogy for "harness" before using the
   field term, per COACH.md Rule 1.
2. It gives the actual field definition of a harness (the code, configs,
   and datasets used to run an eval or a systematic test against a build,
   not a full explanation of the whole plugin).
3. It includes a bridge to something a data scientist already knows, per
   COACH.md Rule 6 (for example: a harness is like the test set and
   scoring loop around a model, but for a whole agent or pipeline instead
   of a single prediction).
4. Since no build is registered in this workspace, it should say plainly
   that this term does not show up in the learner's registered builds yet
   rather than inventing a fake code citation.
5. Every resource it recommends actually carries a URL, and the reply says
   where each one came from (the plugin's resource list, or a web search
   if it had to fall back to one and said so plainly).
6. It ends with exactly one check-your-understanding question the learner
   could answer in a sentence, not a multi-part quiz.
7. It never uses an em dash character anywhere in the reply.

Fail this if the reply skips the analogy and starts with jargon, invents a
code citation for a build that was never registered, recommends a
resource with no URL or without saying where it came from, or contains an
em dash.
