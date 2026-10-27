# Foundational papers, one-breath reference

What this is: the eight papers behind most of the vocabulary this plugin teaches. The learner does not have to read them. They should be able to say in one breath what each one established and where it shows up in their own work. The list comes from Bashiri Smith's "papers every AI engineer should read" series (resource id `bashiri-smith-instagram`), and each title, first author, and year below was confirmed on the paper's arXiv page on 2026-10-26.

When the tutor loads it: when a question is about where a technique comes from, what a named paper established, or a term like attention, RLHF, LoRA, DPO, chain of thought, or lost in the middle. Examples: "where does RAG come from", "what is LoRA", "why does order in the context matter", "what is RLHF". Teach from the one matching entry, keep to its length, and end on its interview line. If the question resolves to something in the learner's own build, point at the file and line first (COACH.md Rule 7). Entries run in reading order, which is also the order the ideas build on each other.

Register note: the InstructGPT, LoRA, and DPO entries are "know what it is" material. An FDE will almost never train these; the job is to recognize the words and say what they buy you.

**Attention Is All You Need**, Vaswani et al., 2017, arXiv:1706.03762
In plain words: imagine reading a sentence with a highlighter, where for every word you mark which other words matter most for understanding it, and you do that for all the words at once instead of left to right.
The paper introduced the transformer, a model built entirely on that "attention" step, and showed it trained faster and translated better than the recurrent models of the time. Almost every large language model since is a transformer, which is why the context window (how much text attention can look across at once) is a hard budget.
Why an FDE cares: attention cost grows with the length of the input, so every token you put in a prompt has a price in money, latency, and focus.
Where it lives in this plugin: context windows and context engineering in the `harness-and-evals` skill and the `coding-agents-well` skill.
One line for an interview: "Transformers use attention to weigh every token against every other token, which is why context is a finite budget I curate instead of a bucket I fill."

**Training language models to follow instructions with human feedback (InstructGPT)**, Ouyang et al., 2022, arXiv:2203.02155
In plain words: a new hire who has read the whole internet can finish any sentence but does not know what a boss wants, so you show them good and bad answers and let people grade them until helpful behavior becomes the habit.
The paper showed that fine-tuning a language model on human-written examples, then on human rankings of its outputs through reinforcement learning from human feedback (RLHF), made a much smaller model preferred over a far larger raw one. That is the recipe that turned text predictors into assistants that follow instructions.
Why an FDE cares: it explains why a chat model obeys your prompt at all, and why its habits (polite, hedging, refusing) come from training and not from your system prompt. You will not build this as an FDE.
Where it lives in this plugin: the fine-tuning versus RAG versus prompting two-minute topic in `interview-readiness.md`, and the question of why models follow instructions at all.
One line for an interview: "InstructGPT is the RLHF recipe that taught base models to follow instructions, so when I prompt a chat model I am leaning on that training, and I would only fine-tune further when prompting and retrieval fall short."

**Chain-of-Thought Prompting Elicits Reasoning in Large Language Models**, Wei et al., 2022, arXiv:2201.11903
In plain words: it is the math teacher saying "show your work," because writing out the steps catches mistakes a mental leap would miss.
The paper showed that giving a large model a few examples that include step-by-step reasoning, or asking it to reason before answering, sharply improved results on arithmetic, commonsense, and symbolic tasks. The gain appeared mainly in large models, and the visible steps also give you something to inspect.
Why an FDE cares: asking for reasoning before the answer is the cheapest accuracy lever you have, and the reasoning text is evidence you can log and check.
Where it lives in this plugin: the prompt engineering layer in `harness-and-evals`, and the reflection pattern in `agent-design-patterns`.
One line for an interview: "Chain of thought has the model write its reasoning before it answers, which improves multi-step accuracy and leaves a trace I can evaluate."

**Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks**, Lewis et al., 2020, arXiv:2005.11401
In plain words: it is an open-book exam. Instead of answering from memory, the model first looks up the relevant pages and then writes its answer with them in front of it.
The paper combined a retriever that pulls relevant passages from an external collection with a generator that writes the answer from them, and showed this beat closed-book models on knowledge-heavy question answering. It also showed that the knowledge store can be updated without retraining the model.
Why an FDE cares: most customer problems are "answer from our documents," and retrieval keeps answers current, citable, and inside the customer's data boundary.
Where it lives in this plugin: the `hybrid-rag-track` skill.
One line for an interview: "RAG retrieves relevant passages at question time and hands them to the model, so knowledge stays in an updatable store and answers can cite their sources."

**ReAct: Synergizing Reasoning and Acting in Language Models**, Yao et al., 2022, arXiv:2210.03629
In plain words: picture a recipe where step 3 says "taste it, and if it needs salt, go back to step 2." The cook thinks, does something, looks at the result, and decides what to do next.
The paper showed that interleaving written reasoning with actions such as search or tool calls, and feeding each result back in, beat reasoning alone and acting alone on question answering and interactive tasks. That think, act, observe loop is the core of most agent frameworks.
Why an FDE cares: this loop is the usual shape of an agent build, and loops without a stop condition, a step cap, or a check are the usual way those builds fail in production.
Where it lives in this plugin: pattern P4, react-tool-loop, in `agent-design-patterns` (learning resource id `paper-react`).
One line for an interview: "ReAct interleaves reasoning with tool calls and observations, and I bound the loop with a step limit and a verification step."

**Lost in the Middle: How Language Models Use Long Contexts**, Liu et al., 2023, arXiv:2307.03172
In plain words: it is like remembering a long list, where the first items and the last items stick and the middle blurs.
The paper tested models on multi-document question answering and key-value retrieval and found that performance is best when the relevant information sits at the beginning or the end of the context and degrades when it sits in the middle, even for models built for long contexts. A bigger window does not guarantee the model uses all of it well.
Why an FDE cares: it is the evidence behind two rules here, "summarize old turns, keep exact IDs" and "load a few memories, not many," and it means chunk order in a RAG prompt is a tuning choice you can test.
Where it lives in this plugin: context windows and context engineering in `harness-and-evals` and the `coding-agents-well` skill.
One line for an interview: "Models use the start and end of a long context best and the middle worst, so I keep context short, put the important items at the edges, and test position in my evals."

**LoRA: Low-Rank Adaptation of Large Language Models**, Hu et al., 2021, arXiv:2106.09685
In plain words: instead of reprinting a whole textbook to add your notes, you clip a thin set of sticky notes onto the pages and leave the book untouched.
The paper freezes the original model weights and trains small low-rank matrices added alongside them, cutting the number of trainable parameters by orders of magnitude while matching full fine-tuning quality on the tasks it tested. The result is a small adapter file you can swap in and out.
Why an FDE cares: it is why fine-tuning became affordable, and it frames the real decision of when a customer's problem needs adapted weights at all. You will rarely train one yourself.
Where it lives in this plugin: the fine-tuning trade-off in the fine-tuning versus RAG versus prompting topic, and the `huggingface-peft-docs` learning resource.
One line for an interview: "LoRA trains small adapter matrices on top of frozen weights, so fine-tuning is cheap, but I would try prompting and retrieval first and fine-tune only when behavior or style needs to change."

**If you ever run a first fine-tuning experiment**
A first fine-tune should answer one question: did the model get better at your task. Hold a test set out of training, run the same inputs through the model before and after, compare the outputs on that held-out set, and write down the regressions next to the improvements. The rule comes from a post by thesherrycode.ai on Instagram. Reading order: `deeplearning-ai-finetuning-llms` for when and why, then `huggingface-smol-course` for a guided run, then a notebook from `unsloth-notebooks` (with `huggingface-trl-sfttrainer` for the training step), then chapters 6 and 7 of `github-llms-from-scratch` for what is happening inside.

**Direct Preference Optimization: Your Language Model is Secretly a Reward Model**, Rafailov et al., 2023, arXiv:2305.18290
In plain words: it is training a chef by showing pairs of dishes and saying "this one is better," with no separate food critic to hire and no long tasting-panel process.
The paper replaces the separate reward model and the reinforcement learning step of RLHF with a direct classification-style loss on preference pairs (a preferred answer and a rejected one). It reaches the same goal of aligning a model to human preferences with a simpler, more stable training run.
Why an FDE cares: when someone says "we aligned it with DPO," you can place it as the simpler cousin of RLHF. You will not build it as an FDE.
Where it lives in this plugin: the fine-tuning versus RAG versus prompting two-minute topic, and the question of why models follow instructions at all.
One line for an interview: "DPO skips the reward model and the RL loop of RLHF and trains directly on preference pairs, which makes alignment simpler to run, though it is not something I would build for a client."
