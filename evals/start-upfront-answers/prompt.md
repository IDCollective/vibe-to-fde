---
name: start-upfront-answers
tags: [start, intake]
runs: 1
max_turns: 15
timeout_seconds: 300
allowed_tools: [Read, Write, Bash, Glob]
---

/vibe-to-fde:start

Here are all the answers up front so you do not need to ask me one at a time:

1. The code lives right here, in this folder.
2. It is a speed test app: it probes a few fake targets and reports latency and throughput.
3. Run it with `npm start`.
4. I am not sure what outside services it touches. Please look in the code.
5. I am a data scientist and I mostly write Python, though this particular build is in JavaScript.

This is my only build, so there is nothing else to register.
