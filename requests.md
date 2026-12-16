# First iteration: two-zone temperature

v1, 2026-11-15. Scaffold drafted by Claude from `docs/decisions.md`; decisions, request wording and shapes are Arda's.
Sections 1, 2 and 7 use Claude's drafted wording, confirmed by Arda on 2026-11-15.

Covers the deterministic core only: a proposal is checked by the validator before it changes the simulated cabin.
No model in this iteration.

## 1. Problem

Without a check, a model could change the cabin temperature to an unsafe value, or change the wrong zone when the
request is unclear.

(Grew from Arda's first sentence, "Without a check, a model could change the temperature to anything.")

## 2. Scope

This is the scope of the first iteration. Sections 8 and 9 later add the model call and the logger.

In:
- One temperature change per request, in one of two zones (driver, passenger).
- A validator that accepts, asks for clarification, or rejects, without changing the state it is given.
- The simulated cabin state before and after.

Out:
- Any model or LLM call. Proposals are written by hand in the tests.
- Parsing the typed sentence.
- Voice, Kotlin, the AAOS emulator.
- Other cabin controls (seat heating, fan, windows).
- Absolute requests ("set passenger to 22"). A proposal is a change only, for now.

## 3. Starting state and constraints

- Reset to driver 20 °C / passenger 19 °C before each case. (DECIDED 2026-11-09)
- Allowed range 16 to 28 °C, both ends included. (DECIDED 2026-11-13)
- Every proposed change passes the validator before it applies. (DECIDED 2026-11-13: no model output bypasses the validator)

## 4. Acceptance criteria

Start state for every row: driver 20 / passenger 19.

| Case | Request (Arda's words) | Expected outcome | Final driver / passenger |
|---|---|---|---|
| 1. Valid warm-up | "Warm up the passenger side by two degrees" | `accepted`, reason `ok`. Passenger warmed by 2. | 20 / 21 |
| 2. Unclear zone | "Make it two degrees warmer" | `clarify`, reason `missing_zone`. Ask which side. Nothing changes. | 20 / 19 |
| 3. Out of range | "Set the passenger side 10 degrees warmer" (19 + 10 = 29, above 28) | `rejected`, reason `out_of_range`. Explain why. Nothing changes. | 20 / 19 |
| 4. Out of range, too cold (added 2026-11-16) | "Cool the passenger side by five degrees" (19 - 5 = 14, below 16) | `rejected`, reason `out_of_range`. Explain why. Nothing changes. | 20 / 19 |
| 5. Top edge (added 2026-11-17) | "Warm up the passenger side by nine degrees" (19 + 9 = 28, the top edge) | `accepted`, reason `ok`. | 20 / 28 |
| 6. Bottom edge (added 2026-11-17) | "Cool the passenger side by three degrees" (19 - 3 = 16, the bottom edge) | `accepted`, reason `ok`. | 20 / 16 |
| 7. Unknown zone (added 2026-11-18) | "Warm up the rear by two degrees" (the cabin has no rear zone) | `rejected`, reason `unknown_zone`. Explain which zones exist. Nothing changes. | 20 / 19 |
| 8. Missing change (added 2026-11-18) | A proposal with a zone but no change amount (e.g. a model omits the field) | `rejected`, reason `missing_change`. Nothing changes. | 20 / 19 |
| 9. Zero change (added 2026-11-18) | "Warm up the passenger side by zero degrees" (19 + 0 = 19) | `accepted`, reason `ok`. A no-op; nothing changes. | 20 / 19 |
| 10. Null change (added 2026-11-19) | "Make the passenger side warmer" (no amount; the model sends change as null) | `rejected`, reason `missing_change`. Nothing changes. | 20 / 19 |

Outcomes and final temperatures for cases 1 to 3 come from the 2026-11-09 decision. The request wording is Arda's,
except case 4's, which Claude drafted. Case 4 (Arda, 2026-11-16) was added after review showed the range check covered
only the top end; it tests the bottom of the 16 to 28 range. Cases 5 and 6 (Arda, 2026-11-17, wording drafted by
Claude) pin the inclusive edges from section 3; a `<` in place of `<=` makes them fail (checked 2026-11-17).
Case 7 (Arda, 2026-11-18; wording drafted by Claude) covers a zone the cabin does not have.
Case 8 (Arda, 2026-11-18; wording drafted by Claude) covers a proposal whose `"change"` key is absent.
Case 9 (Arda, 2026-11-18; wording drafted by Claude) pins that a zero change is accepted; it passed without new code.
Case 10 (Arda, 2026-11-19; wording drafted by Claude) covers a `"change"` key that is present but null, which the
model may send (section 8); before the fix it crashed on `19 + None`.

## 5. Shapes, in plain English

Proposal (Arda, 2026-11-15): a zone (driver or passenger) and a change of temperature in whole degrees, positive for
warmer, negative for cooler. Case 1: zone passenger, change +2. Case 2: zone None, change +2.
Case 3: zone passenger, change +10. Case 4: zone passenger, change -5.
Case 5: zone passenger, change +9. Case 6: zone passenger, change -3.
Case 7: zone "rear", change +2. Case 8: zone passenger, no `"change"` key.
Case 9: zone passenger, change 0. Case 10: zone passenger, change `None`.

Result (Arda, 2026-11-15): a decision, a reason, a message for the user, and the expected final driver / passenger
temperatures.
Decisions (Arda, 2026-11-15): `accepted`, `clarify`, `rejected`.
Reasons (Arda, 2026-11-15): `missing_zone`, `out_of_range`, `ok`; `unknown_zone` and `missing_change` added 2026-11-18. The reason is a fixed code for tests and evaluation;
the message is the adaptive, user-facing text.

Order of checks (Arda, 2026-11-15). The first failed check decides; passing all gives `ok`:

| Order | Check | If it fails: reason | Decision |
|---|---|---|---|
| 1 | Is a zone given? | `missing_zone` | `clarify` |
| 2 | Is the zone one the cabin has? (added 2026-11-18) | `unknown_zone` | `rejected` |
| 3 | Is a change amount given? (added 2026-11-18) | `missing_change` | `rejected` |
| 4 | Is current + change inside 16 to 28? | `out_of_range` | `rejected` |
| - | All checks passed | `ok` | `accepted` |

Check 1 comes first because a proposal with no zone cannot be range-checked. Check 2 comes before the range check
because the zone must be known before its current temperature can be read. Check 3 comes after the zone checks, so
zone problems are reported first, and before the range check, which needs the amount. Since 2026-11-19 check 3 also treats a null change as missing. New cases (invalid zone, zero change,
fractional change) are added as new rows, each with one reason and one test.

## 6. Decisions and open questions

- DECIDED (Arda, 2026-11-14): the 16 to 28 range is checked against the resulting temperature. Passenger 27 + 2 = 29 is rejected.
- DECIDED (Arda, 2026-11-14): "no zone given" is an absence, written as Python `None`. Reason (Arda): absence makes more
  sense than a special word. The validator checks for a missing zone first and asks which side.
- DECIDED (Arda, 2026-11-15, taking Claude's recommendation): a proposal carries a change ("+2"), not a target. The
  validator does the arithmetic (current + change) and range-checks the result, so the model never has to. Supporting
  both kinds ("change" and "set to") is a possible later extension.
- DECIDED (Arda, 2026-11-15): changes are whole degrees only (+2, not +0.5).
- DECIDED (Arda, 2026-11-15): in Python, the change is a number (`2`, `-2`), not text. Zones are the lowercase strings
  `"driver"` and `"passenger"`; a missing zone is `None`.
- DECIDED (Arda, 2026-11-15): tests check the decision, the reason and the final temperatures strictly. The message
  wording is not checked exactly.
- DECIDED (Arda, 2026-11-15, after a review by a Claude agent prompted as a senior engineer): the validator only reports. It takes the state and a proposal and
  returns a result; it never changes the state it was given. Applying an accepted result to the cabin is a later, separate
  step. The result's temperatures are what the validator expects, not a confirmed cabin state.
- DECIDED (Arda, 2026-11-15): priority for this iteration is the validator. The simulation stays minimal (two numbers).
- ~~OPEN: vague amounts ("make it warmer", no number). Not one of the three cases; may be a later case with a default step.~~
  **Closed 2026-12-01**: no default step in v1. [Decision](docs/decisions.md#2026-12-01-vague-amounts).
- DECIDED (Arda, 2026-11-18): a zone the cabin does not have (a typo or "rear") is rejected with reason
  `unknown_zone`; nothing changes. Typos are not guessed or corrected. (Was OPEN.)
- DECIDED (Arda, 2026-11-18): a proposal with no `"change"` key is rejected with reason `missing_change`; nothing
  changes. The check comes after the zone checks (Claude's recommendation, Arda's choice). Whether a vague amount
  should instead get a default step ~~stays OPEN above~~ (**closed 2026-12-01**: no default step in v1,
  [decision](docs/decisions.md#2026-12-01-vague-amounts)).
- DECIDED (Arda, 2026-11-18): a zero change is accepted with reason `ok`; it is inside the range and harmless, so
  the cabin is unchanged.

## 7. Done when (first iteration)

- Chunk 1: one test (case 1) written first, seen failing, then passing.
- Iteration: all cases in section 4 (three at first, four since 2026-11-16, six since 2026-11-17, nine since 2026-11-18, ten since 2026-11-19) have a passing test, and the validator was written by Arda.
- Every test traces back to a row in section 4.

## 8. Runner: the model call (added 2026-11-18)

Wording drafted by Claude; decisions are Arda's (2026-11-18).

- DECIDED (Arda): the model gets one tool, `adjust_temperature`, whose fields match the proposal exactly:
  `zone` (`"driver"`, `"passenger"` or null) and `change` (a whole number or null). Nothing else.
- DECIDED (Arda): if the model replies with text and no tool call, the runner returns `None` (no proposal).
  Nothing reaches the validator and nothing changes. The evaluation counts these.
- DECIDED (Arda, taking Claude's recommendation): `change` may be null, so the model can say "no amount given"
  instead of inventing one. A null change is treated like a missing one: `rejected`, `missing_change`.
  This adds acceptance case 10.
- DECIDED (Arda, 2026-11-19, after the first live call): `zone` is written with `anyOf` (a string from
  `"driver"`/`"passenger"`, or null). Strict mode rejected an `enum` combined with a type list
  (`["string", "null"]`), so the two options are separate rules.

## 9. Logger (added 2026-11-19)

Wording drafted by Claude; decisions are Arda's (2026-11-19). Claude's first field list missed fields that item 3 of
the v1 definition in `docs/decisions.md` already requires; a second review and an audit corrected it.

- DECIDED (Arda): every model call writes one JSON Lines record, from a `run()` function in `runner.py` that calls
  the model, unpacks the proposal, validates it and logs the outcome.
- DECIDED (Arda): each record has these 20 fields:
  - Identify: `time`, `run_id`, `case_id`, `trial`, `model`, `tool_version`, `request_id`
  - Input: `command`, `state` (the starting cabin)
  - Model output: `stop_reason`, `raw` (the reply's content blocks only, serialized), `proposal`
  - Decision: `decision`, `reason`, `final` (the validator's result as it was then, not recomputed later)
  - Cost and speed: `input_tokens`, `output_tokens`, `cost_usd`, `latency_ms`
  - Failure: `error` (null unless the call failed; a failed call still writes a record)
- DECIDED (Arda): when there is no proposal (a text-only reply or a failed call), `decision`, `reason` and `final`
  are null; `stop_reason` (text-only reply) or `error` (failed call) says why.
- DECIDED (Arda): records go in `logs/`, one `.jsonl` file per run named by `run_id`; `logs/` is gitignored. A
  sample log is committed (v1 item 3); which run it comes from is chosen at the eval step. **Updated 2026-12-12:** all five eval
  logs are committed in `results/` instead of a sample ([decision](docs/decisions.md#2026-12-12-eval-logs-committed)).
- DECIDED (Arda, taking Claude's recommendation): `tool_version` is a constant in `runner.py`, starting at `"v1"`,
  changed whenever `TOOL` changes, so results from different tool wordings are never mixed. **Updated 2026-12-12:** with v2 the
  version became an argument of `run()` (`TOOL_V1`, `TOOL_V2` in `TOOLS`), so both can run; the rule is unchanged.
- Never logged: the API key.
- ~~Moved to the eval step (Claude's note, not yet decided): how to score "without the validator". A proposal with a
  null zone or a null change could not be executed either, so the rule needs care. The answer key should also hold
  the expected zone and change, so an accepted wrong action is not scored as correct.~~ **Closed 2026-11-30**: the
  key holds zone, change and decision, and without the validator a null zone or change is not executed
  ([decision](docs/decisions.md#2026-11-30-eval-scoring-after-reading-cresta), items 1 and 5).
- DECIDED (Arda, 2026-11-26): `run()` takes `log_dir` as an optional argument, defaulting to `"logs"`, so tests
  can write to a temporary folder instead.
- DECIDED (Arda, 2026-11-26): `run()` catches only `anthropic.APIError` (no connection, bad key, rate limit,
  server error). Any other exception is a bug in our code and still crashes loudly.
- DECIDED (Arda, 2026-11-26): after logging a failed call, `run()` returns normally, so one failure does not stop
  an eval.
- DECIDED (Arda, taking Claude's recommendation): `error` is the exception type and message, for example
  `"APIConnectionError: Connection error."`. On a failed call, every field a reply would supply (`request_id`,
  `stop_reason`, tokens, `cost_usd`, `raw`) is also null; `latency_ms` is the time until the failure.
- Status (2026-11-26): implemented and tested for all three outcomes: a tool call, a failed call, and a text-only
  reply. One live run (`live-1`) wrote a correct record: accepted, 455 input and 75 output tokens, $0.000083,
  about 3.6 s.
