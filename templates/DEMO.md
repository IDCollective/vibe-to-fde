# {{build_name}}: three-minute demo script

_Rehearse this out loud. It is a script to say, not a document to read from during the actual interview._

## The hook (about 15 seconds)

{{hook_line}}

<!--
One sentence: why anyone should care. Not what the build is, why it
matters. "Every week I'd forget to check whether the thing I wanted had
gone on sale, so I built something that checks for me" beats "this is a
price monitoring script."
-->

## The problem (about 30 seconds)

{{problem_beat}}

<!--
What breaks, or what's annoying, without this. Concrete, specific, one
or two sentences.
-->

## The architecture, in one breath (about 45 seconds)

> {{interview_sentence}}

{{architecture_beat}}

<!--
Say the interview sentence conversationally, then walk through it left
to right the way you'd trace a diagram with your finger: what happens
first, then what, ending at the output. Keep it to the shape, not every
component; three or four beats, not eight.
-->

## One gap, found and fixed, with the number (about 45 seconds)

{{gap_beat}}

<!--
Pick the single most concrete gap-to-fix story in the build's gaps.json
(status: fixed). State it in the two-minute-answer shape from
harness-and-evals: what the gap was, why it was a gap, what changed, and
the actual number that shows it helped. "I added retries" is not this.
"Before, a flaky network call failed the whole run about 1 in 20 times
with no retry; I added three retries with exponential backoff, and
reruns of the same 50 cases now fail 0 times" is.
-->

## What I'd do next (about 15 seconds)

{{next_beat}}

<!--
One or two sentences, matching the README's "what I'd do next" section.
Naming the next real step, not a vague "more testing," is itself part
of the credible answer.
-->

## Rehearsal notes

{{rehearsal_notes}}

<!--
Anything the learner should watch for when practicing out loud: a beat
that's running long, a place they tend to hedge instead of stating the
number plainly, a follow-up question they should expect and already
have an answer for.
-->
