# Cabin Command

A small, testable example of a common pattern for AI agents that take actions: **a model proposes an action, and
deterministic code decides whether it is allowed.** The setting is a car cabin's two-zone temperature control.

## The problem

Without a check, a model could change the cabin temperature to an unsafe value, or change the wrong zone when the
request is unclear. The model is never trusted to decide on its own whether an action is allowed.

## How it works

```
"Warm up the passenger side by two degrees"
        |
        v
Model (Claude Haiku 5.5, strict tool use)      proposes   {"zone": "passenger", "change": 2}
        |
        v
Validator (plain Python, no model)             returns    {"decision": "accepted", "reason": "ok",
        |                                                  "final": {"driver": 20, "passenger": 21}}
        v
The validator only reports; it never changes the cabin state it is given.
```

Two layers, each holding without trusting the other:
1. **Schema** (strict tool use): the proposal has the right shape and types.
2. **Validator** ([`validator.py`](validator.py)): the proposal makes sense for this cabin. Checks run in order, and
   the first failure decides:

| Order | Check | If it fails |
|---|---|---|
| 1 | Is a zone given? | `clarify`, `missing_zone` |
| 2 | Is it a zone this cabin has? | `rejected`, `unknown_zone` |
| 3 | Is a change amount given (not missing, not null)? | `rejected`, `missing_change` |
| 4 | Is the resulting temperature within 16 to 28 °C? | `rejected`, `out_of_range` |
| - | All passed | `accepted`, `ok` |

## Status

| Part | State |
|---|---|
| Validator and unit tests | Done: 10 cases, each traced to the [spec](requests.md) |
| Live model call | Done: one manual call with case 1 (2026-11-19); `runner.py`, 5 unit tests |
| Logging of every model call | Done: `run()` writes one JSON Lines record per call to `logs/`, tested for a tool call, a failed call and a text-only reply; one live run (2026-11-26) |
| Evaluation (30 to 50 commands, model vs. baseline, with and without the validator) | Not started |
| CI | Done: ruff and pytest on every push, Python 3.14 ([workflow](.github/workflows/ci.yml)) |

## Run the tests

Uses Python 3.14, the version CI tests.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Results

Pending. The evaluation will report accuracy, False Executes (actions carried out that should not have been) and false
refusals, with and without the validator, plus consistency across repeated runs.

## Limitations

- Two zones and whole degrees only; the cabin is simulated as two numbers.
- Changes only ("two degrees warmer"), not absolute targets ("set to 22").
- Vague amounts ("make it warmer") get no default step: the model should send a null change, and then nothing
  changes. The validator can't catch an amount the model guesses.
- No confirmation step, driver authentication or vehicle-state rules (for example, driving vs. parked).
- Not a safety-certified system; it demonstrates a pattern, not a product.

## Design record

- [`requests.md`](requests.md): the spec, acceptance cases, reason codes and check order.
- [`docs/decisions.md`](docs/decisions.md): dated decisions, including the v1 definition of done.
- [`docs/reading.md`](docs/reading.md): articles read, what I took from each, and how it applied.

## Background reading

- OWASP, [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/): enforce
  authorization downstream rather than letting the model decide.
- Afroze et al., [From Intent to Action: Benchmarking LLM Safety in Vehicle Voice Command Authorization](https://arxiv.org/abs/2609.19630)
  (2026): source of the False Execute metric.
- Anthropic, [Strict tool use](https://platform.claude.com/docs/en/agents-and-tools/tool-use/strict-tool-use).
