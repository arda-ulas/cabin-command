# Reading record

Articles read for this project: takeaways and the stage they were read at. Not decisions; those go in `decisions.md`.

## 2026-11-30 Cresta: How Cresta Grades Its Agents

[Article](https://cresta.com/blog/how-cresta-grades-its-agents-evaluators-in-an-llm-world) (Lillian Zhao and Renjie Li,
2026-08-03; vendor blog). Stage: before the eval (v1 item 4).
Read by Arda in part and discussed with Claude, who worked from a web-fetch agent's report of the full text.

Takeaways (Arda's words):
1. Check the proposal too, right final temps can hide wrong guesses.
2. Exact checks for structured data, judge for meaning in text.
3. The score depends on the grader, not just the agent.
4. Check the answer key too, a wrong key fails the model unfairly.

Limits (Claude's note): the 94% to 71% example gives no sample size and reports no human review of the newly failed
cases.

What it means for the eval: see [2026-11-30 Eval scoring](decisions.md#2026-11-30-eval-scoring-after-reading-cresta).

## 2026-12-01 Afroze et al.: From Intent to Action

[Paper](https://arxiv.org/html/2609.19630) (arXiv 2609.19630, 2026), benchmarking LLM authorization of vehicle voice
commands. Stage: before the eval (v1 item 4).
Arda read sections 2.3 and 4.2 and discussed Table 4 and the conclusion with Claude, who read the full text.

Takeaways (Arda's words):
1. Zero false executes means nothing if it refuses everything.
2. They only recommended a validator, ours measures with and without it.

Takeaway (Claude's wording, agreed in discussion):

3. A False Execute is executing when the key says not to, so "passenger" asked and "driver" changed is not one. It is
   a wrong action and gets its own line (Arda's decision).

Limits (from the paper): synthetic scenarios, Reference Decisions checked internally rather than by independent
annotators, some small classes, False Execute ignores severity, and the policy comparison used one small model.
