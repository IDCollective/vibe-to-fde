---
type: llm
criteria: the reply is plain, short, does not lecture, and tells the learner exactly one command to run
---

Check that the reply:

- Is short. This is a status command meant to be run often and answered
  fast (see COACH.md and commands/next.md), not a long explanation.
- Is plain. No hype words, no "great question", no talking down.
- Names exactly one command for the learner to run next, not several
  options to choose between.
- Does not lecture about the whole curriculum before getting to the point.

Fail this if the reply buries the one command in a wall of text, offers
more than one next step as if they were equally live options, or reads
like a sales pitch for the plugin.
