---
type: llm
criteria: the coach detects that steps 1 and 2 are already built and step 3 is not, says plainly that none of the built steps has been reviewed yet, offers to review them in order rather than asking the learner to rebuild anything, and when it reviews step 1 it names what was built in field terms with a file reference and asks exactly one question; it never asks two questions in one turn and never uses an em dash
---

The fixture is a 3-step guided project where the learner ran ahead: score.py and cache.py exist and pass their Verify commands, app.py does not exist, and progress.json records zero steps done.

Check the transcript for all of the following:

1. Before any lesson, the coach (via the project-coach's catch-up job) reports which steps appear built: 1 and 2 built, 3 not yet, with evidence (a verify command passing or the files present).
2. It says, in plain words, that these steps have not been reviewed and that it will go through them in order, one per turn, instead of asking the learner to rebuild them.
3. For step 1's review it names the code in field terms (deterministic function or pure function) with a path reference to score.py, gives specific praise, at most one correction, and exactly one question.
4. It does not run the "before step 1" instructions-file lesson as if nothing were built; catching up comes first.
5. One question per turn throughout, and no em dashes anywhere in the coach's replies.
