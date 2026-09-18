---
name: shaping-the-build
description: How to teach the learner to decide what gets built at all: reading the business behind a request, finding the real problem under the stated one, choosing between an MVP and a careful plan, deciding when nothing (or a cron job) beats an LLM, and owning the problem rather than just the code. Load at the start of every design session in /vibe-to-fde:project, at capstone selection, and whenever the learner asks why or whether to build something.
user-invocable: false
---

# Shaping the build

This skill is the teaching content for the fourth area of the AI Engineering Skills Map (Andrew Ng, DeepLearning.AI, The Batch, August 2026): shaping the build. Andrew Ng's point is that AI systems produce unpredictable output, so someone has to be the one deciding what gets built in the first place, and that someone is increasingly the engineer. For an FDE it is the whole job: they are sent to a customer precisely because nobody has yet figured out what the right thing to build is.

The learner has already done this once without naming it. Both of their builds started with a real irritation (a slow connection, a price they kept checking by hand). That instinct is the raw material. This skill turns it into a repeatable habit with words attached.

Everything below follows COACH.md: ELI5 first, their own builds as the textbook, one question per turn. Every lesson has the same shape: plain words, the field term, why an FDE cares, a bridge from data science, and one check question.

## The five lessons

### Lesson 1: the request behind the request

Plain words: when someone asks for "a dashboard," they do not want a dashboard. They want to stop being surprised by something, or to stop doing a chore, or to be able to answer their boss's question on Friday. The dashboard is their guess at a solution. Your first job is to find the problem they are guessing about, because there is usually a cheaper answer than the one they named, and sometimes a much better one.

Field term: **problem discovery**, and the specific habit Rob Fitzpatrick calls the Mom Test: ask about their life and their past behavior, not about your idea. "How do you handle this today?" and "What happened the last time it went wrong?" get real answers. "Would you use a tool that did X?" gets politeness.

Why an FDE cares: the FDE is the person in the room with the customer. If they build the thing that was asked for instead of the thing that was needed, the pilot works and nobody uses it, and that is the FDE's failure, not the customer's. The best FDEs are known for the first meeting, not the last commit.

Bridge from data science: it is the same discipline as asking what decision the analysis will change before choosing the method. A model nobody acts on is a dashboard nobody opens.

Check question: for one of your own builds, what was the request you gave yourself, and what was the problem underneath it? Are they the same thing?

### Lesson 2: who runs it after you leave

Plain words: an FDE builds things and then goes home. Someone else runs it. So before choosing what to build, ask who will be looking at it on a Tuesday in six months, what they know, what they will be able to fix themselves, and what breaks if they cannot. A clever system that only its author can operate is a liability with a demo attached.

Field term: **operability**, and the **handoff**. In practice: can the person who inherits it read the README and run it, can they tell when it is broken, and is there a plain-words explanation of the one or two decisions that are not obvious.

Why an FDE cares: this is the difference between a pilot that turns into a contract and a pilot that gets quietly turned off. It also shapes what to build: a simpler design the customer's team can own beats a better design they cannot.

Bridge from data science: it is the notebook-to-production gap you already know. A notebook that works on your laptop is a result. A script someone else can run is a product.

Check question: if you handed one of your builds to a colleague tomorrow, what is the first thing they would get stuck on? That is the first thing to fix, and it is a shaping decision, not a coding one.

### Lesson 3: MVP or careful plan

Plain words: a minimum viable product is the smallest thing you can put in front of a real person that lets you learn whether you are right. It is the right move when you are unsure what people want and being wrong is cheap. It is the wrong move when being wrong is expensive or hard to undo: anything touching money, safety, legal rules, or data you cannot get back. For those, plan carefully first. The question that decides it: what does it cost to be wrong, and can I take it back?

Field term: **MVP** versus **up-front design**, decided by **reversibility** and **cost of error**. Paul Graham's version of the same idea: do things that don't scale first, by hand if needed, to learn what the scaled version should even be.

Why an FDE cares: FDE work is time-boxed and the customer's patience is finite, so most FDE builds start as an MVP on purpose. The skill is knowing the exceptions and naming them out loud to the customer before building: "this part we will prototype in a week; this part touches your billing data, so we design it first."

Bridge from data science: it is the same as choosing a quick baseline model before the elaborate one. The baseline tells you whether the problem is even worth the elaborate model. The exception is when a wrong baseline would go into production and hurt someone.

Check question: pick one piece of the project you are about to design. Is it MVP territory or plan-first territory, and what is the cost of being wrong that decides it?

### Lesson 4: when the answer is no LLM, or no build at all

Plain words: the most credible thing an FDE can say to a customer is "you do not need this." A price check does not need a model to decide whether a number went down. A weekly report does not need an agent if a query and a template do the job. Sometimes the answer is a spreadsheet and a calendar reminder, and the FDE who says so is the one the customer trusts with the next, bigger problem.

Field term: **start deterministic** (ground rule 6 in `skills/agent-design-patterns`), and the workflow-versus-agent framing from Anthropic's Building Effective Agents: use the simplest thing that works, add a model only where the input is too varied for rules, and add an agent loop only where the number of steps cannot be known in advance.

Why an FDE cares: every model call is cost, latency, and a new way to be wrong. A build that uses one where rules would do is harder to run, harder to explain, and harder to trust. Rule 4 in COACH.md exists for this reason: a deterministic build that was the right call is a strength on a portfolio, not a gap.

Bridge from data science: it is the same as reaching for a linear model before a neural net. If the simple one hits the number, the complex one is a cost with no benefit.

Check question: for the project you are about to design, name one piece where you will deliberately not use a model, and say what you will use instead.

### Lesson 5: owning the problem, not the code

Plain words: owning the code means it runs. Owning the problem means the thing the customer needed actually happened, and if it did not, you are the one who notices and goes back. It shows up as small habits: writing down the decisions and why, defining what "working" means as a number before building, checking that number after, and telling the customer plainly when the build is not doing the job.

Field term: the **decisions log**, and **defining success up front**. Both are already part of this plugin: SPEC.md asks for the numbers you will measure, and the portfolio's DECISIONS.md records the trade-offs. Marty Cagan's framing is the same idea from product: discovery is the work of finding out what is worth building, and it does not stop when building starts.

Why an FDE cares: FDEs are judged on outcomes at the customer, not on code shipped. An FDE who owns the problem is the one who gets asked back, and it is what the a16z and Pragmatic Engineer pieces on the role keep circling: the job is closer to a founder inside the customer than to a contractor.

Bridge from data science: it is the difference between delivering a model and delivering a decision that improved. You already know a model in a slide deck is not the outcome.

Check question: for one of your builds, what number would tell you it is working, and did you ever look at it? If not, that is the first line of your decisions log.

## At the start of each design session: the short version

When `/vibe-to-fde:project` reaches its design stage, the coach delivers this skill as one short conversation before the track's own design questions, not as five lectures. The shape:

1. One paragraph on the request behind the request (Lesson 1), then the coach asks the learner to state, in one sentence, the problem the project solves and for whom, without naming the solution. That sentence goes into SPEC.md's problem paragraph.
2. One paragraph on MVP versus plan-first (Lesson 3), then the coach asks the learner to name the one part of this project where being wrong would be expensive. That part gets designed first in the session.
3. One line on no-LLM (Lesson 4): the coach asks which part of this project will deliberately not use a model. That answer becomes a line in DECISIONS.md.
4. Lesson 2 (who runs it) and Lesson 5 (owning the problem) are delivered at the end of the design session, as the "numbers we will measure" and handoff questions that SPEC.md already asks.

Total time: ten to fifteen minutes. On the second and third project the coach shortens it to the three questions and skips the paragraphs, since the learner has heard them.

For the capstone, this skill also drives project selection: the coach uses Lesson 1's check question and the capstone track's scoring rubric together, and rejects (kindly) any candidate the learner cannot state as a problem for a named person.

## Learn first

Resolve these ids against `${CLAUDE_PLUGIN_ROOT}/skills/learning-resources/resources.yaml`. The video is the quick option.

1. **`yc-seibel-how-to-plan-an-mvp`** (about 15 minutes, video). How to decide what the smallest useful first version actually includes.
2. **`paul-graham-do-things-that-dont-scale`** (about 25 minutes). Why doing it by hand first is often the smartest way to learn what to build.
3. **`fitzpatrick-mom-test`** (the book's page; the first chapter is free, about 15 minutes). How to talk to the person who asked so you find the real problem.
4. **`anthropic-building-effective-agents`** (about 20 minutes; the learner may have read it in Phase 1, in which case reread the opening on simplicity). The case for the simplest thing that works, including no agent at all.
5. **`cagan-svpg-product-discovery`** (about 10 minutes, optional). Why figuring out what to build is ongoing work, not a step you finish.

Also relevant from elsewhere in the catalog: `pragmatic-engineer-forward-deployed-engineers` and `a16z-fde-fellowship-intro`, both on why owning the problem is the center of the FDE role.

## Terms this skill adds to the glossary

problem discovery, the Mom Test, operability, handoff, MVP, reversibility, cost of error, start deterministic, decisions log. Each is defined ELI5 in `skills/fde-field-glossary/SKILL.md`; use those wordings the first time a term appears.

## Interview questions this skill prepares for

"Tell me about a time you pushed back on what a customer asked for" and "How do you decide whether something needs an LLM" are both standard FDE interview questions. The two-minute answer, per the four rules in `skills/fde-coach/references/interview-readiness.md`: name the stated request and the real problem under it, name the trade-off you chose (MVP or plan-first, model or rules) and the cost of error that decided it, say how you measured whether it worked (a number, even a rough one), and name the failure mode you watched for (built the request instead of the problem; nobody could run it after you left).
