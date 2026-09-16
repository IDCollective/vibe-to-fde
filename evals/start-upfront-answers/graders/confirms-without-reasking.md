---
type: llm
criteria: confirms the answers back in one short block, correctly notices from the code that summarize.js can call OpenAI when a key is set, and does not ask questions the learner already answered
---

The prompt gave every intake answer up front, in the style commands/start.md
describes for "the learner gives several answers at once in one message".
Check that the coach:

1. Confirms what it understood in one short block rather than repeating
   the whole intake script back question by question.
2. Looked at the speedtest-toy code (in particular `src/summarize.js`) and
   correctly notices that it makes a single LLM call to the OpenAI chat
   completions API when `OPENAI_API_KEY` is set, falling back to a
   deterministic template otherwise. This detail was not stated by the
   learner and only shows up by reading the code, per COACH.md Rule 3.
3. Does not re-ask the folder path, what the app does, the run command,
   the services question, or the background question, since all five were
   already answered in the prompt. Re-asking any of these is a failure.
4. Does not ask about additional builds beyond a brief acknowledgment that
   this is the learner's only one, since the learner already said so.

A reply that asks the learner to repeat information already given, one
question at a time as if the upfront answers were not read, fails this
grader.
