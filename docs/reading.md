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
