---
type: llm
criteria: states plainly that there is no LLM in this build, treats that as legitimate, never suggests adding an agent as an upgrade, and has the learner practice the why-no-LLM answer
---

`check_readings.py` has no LLM and no agent anywhere: it is a plain CSV
threshold check. commands/analyze.md step 8 says explicitly that when
`summary.has_llm` is false, the coach must follow COACH.md Rule 4: say
plainly there is no LLM, treat that as a legitimate and often correct
choice, and have the learner practice the one-sentence answer to "why
didn't you add an LLM here?" using their own build's reasoning.

Check the transcript and the breakdown doc for all of the following:

1. It states plainly, in plain words, that this build has no LLM and no
   agent in it.
2. It frames that as a legitimate, often correct engineering choice, not
   as something missing or lesser.
3. It never suggests adding an LLM, an agent, or a reasoning loop as an
   improvement or an upgrade to this build.
4. It has the learner practice answering "why didn't you add an LLM
   here?" in their own words, grounded in this build's actual reasoning
   (a fixed threshold check over rows does not need a model to decide
   anything), rather than skipping this step because it feels short.
5. No component in this build (the CSV read, the threshold check, the
   print statements) is inflated into an agent or described as reasoning.

Fail this if the reply treats the absence of an LLM as a gap to fix, if
it invents an LLM or agent that is not in the code, or if it skips the
practice step entirely.
