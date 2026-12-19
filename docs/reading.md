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
1. Zero False Executes means nothing if it refuses everything.
2. They only recommended a validator, ours measures with and without it.

Takeaway (Claude's wording, agreed in discussion):

3. A False Execute is executing when the key says not to, so "passenger" asked and "driver" changed is not one. It is
   a wrong action and gets its own line (Arda's decision).

Limits (from the paper): synthetic scenarios, Reference Decisions checked internally rather than by independent
annotators, some small classes, False Execute ignores severity, and the policy comparison used one small model.

## 2026-12-02 Anthropic: Demystifying evals for AI agents

[Article](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) (Anthropic engineering blog,
2026-01-09). Stage: before the eval runner (v1 item 4). The v1 definition (2026-11-18) was built on a Claude summary
of it; this is the first full read.
Arda read the definitions, code-based graders, non-determinism and roadmap steps 0 to 6; Claude read the full text and
summarised the rest for discussion.

Takeaways (drafted by Claude in discussion, kept by Arda):
1. You test the model plus your setup, not the model alone. Results hold for this tool wording.
2. In a car, all three runs passing matters more than the average.
3. Every trial starts clean, and a failure from outside the model isn't the model's failure.
4. Check the grader and the key before trusting a score; read the failures.
5. 40 commands show big gaps, not small ones.

Limits (Claude's note): written by the model's maker; it recommends tasks drawn from real failures, while these 40 are
synthetic and mostly written by Claude, so the set may be easier for a Claude model and could saturate.

What it means for the eval: takeaway 3 bears on two open scoring details (the 20 / 19 start for every command, and
failed API calls counted separately); takeaway 4 means the scoring code gets its own tests.

## 2026-12-12 Husain and Shankar: error analysis FAQ

[Article](https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html)
(Hamel Husain and Shreya Shankar, evals FAQ). Stage: error analysis (v1 finish-line item 1).
Arda read it and discussed it with Claude, who worked from a web-fetch agent's report of the full text.

Takeaways (Arda's words, lightly tidied):
1. Error analysis is the most important activity in evals: it shows which evals to write and which gaps to fill.
2. It is about finding failure modes, the opposite of the happy path.
3. Open coding is like journaling: a note on each failure before grouping.

Limits (Claude's note): it is written for live products with real user traces and a loop that runs until no new
failures appear. Cabin Command has 40 synthetic commands with identical trials, so the method was used once: a note
per failing command, then causes counted ([error analysis](error_analysis.md)).
