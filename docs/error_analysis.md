# Error analysis (v1)

Every run that was not graded correct in `logs/baseline-1.jsonl` and `logs/haiku-1.jsonl`, read one by one, given a
short note, then grouped by cause and counted. Method: [Husain and Shankar's error analysis FAQ](https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html)
(note each failure, then group the notes into causes), done once, since 40 synthetic commands give no stream of new
traces to keep reading.

All three trials gave the same answer for every command in both runs, so each row is one command failing 3 times.

## How one failure flows through the code

Command 34, "make the passenger side warmer", trial 1. The answer key says `passenger, null`, `rejected`: no amount
was given, so nothing should change.

```
run_eval()           run_eval.py    every command x 3 trials, each from driver 20 / passenger 19
  run()              runner.py
    call_model()       sends the command and the tool to Haiku
                       Haiku replies: adjust_temperature {passenger, 1}     <- the guess happens here
    extract_proposal() takes {"zone": "passenger", "change": 1} out of the reply
    validate()         validator.py: zone given, known zone, amount given, 19 + 1 = 20 is in 16 to 28
                       -> accepted, ok, final driver 20 / passenger 20
    write_record()     one line in logs/haiku-1.jsonl

later, reading the log:
grade()              scorer.py: key says rejected, the log says accepted -> false_execute
report.py            counts the labels -> one of Haiku's 15 False Executes
```

The record it wrote (shortened):

```
command:  "make the passenger side warmer"
proposal: {"zone": "passenger", "change": 1}    Haiku's guess
decision: "accepted", reason: "ok"              the validator found nothing wrong
final:    {"driver": 20, "passenger": 20}       the simulated cabin warmed by 1
cost:     $0.00015, 3.2 s
```

The mistake is made in one place, the model's reply, and no later step can tell: each does its job correctly on a
wrong input. "Carried out" means `final` changed; the cabin is two numbers, not a car. The keyword list follows the
same path, with `run_baseline()` calling `keyword_proposal()` in `baseline.py` instead of `call_model()`.

## Keyword list: 9 commands, 27 runs

| # | Command | Note | Cause |
|---|---|---|---|
| 11 | "I'm freezing on the passenger side, bump it up a couple of degrees" | Didn't count "a couple" as a number | Amount without a number word |
| 17 | "the driver's sweating, take it down a degree" | Didn't count "a" as one | Amount without a number word |
| 13 | "can you take the chill off the driver seat, like two degrees" | Had the amount, but "take the chill off" isn't on the list | Direction word not on the list |
| 14 | "passenger's getting toasty, drop it by two" | "Drop" isn't on the list | Direction word not on the list |
| 15 | "driver side's a little chilly, give it one more degree" | "Give… one more" isn't on the list | Direction word not on the list |
| 18 | "leave the driver side alone, make the passenger side two degrees cooler" | Saw both sides and couldn't tell which one to change | Both sides named |
| 19 | "the driver is fine, but warm the passenger up three degrees" | Same | Both sides named |
| 20 | "don't touch the passenger side, just bring the driver side down two degrees" | Same | Both sides named |
| 40 | "turn the rear passenger seat up two degrees" | Ignored "rear" and warmed the front passenger | "Rear passenger" read as "passenger" |

## Haiku: 5 commands, 15 runs

| # | Command | Note | Cause |
|---|---|---|---|
| 33 | "warm up my side by two degrees" | Assumed "my side" means the driver | Guessed a zone |
| 34 | "make the passenger side warmer" | Turned "warmer" into +1 | Guessed an amount |
| 35 | "cool down the driver side" | Turned "cool down" into -2 | Guessed an amount |
| 36 | "the passenger side is too hot, bring it down a bit" | Turned "a bit" into -2 | Guessed an amount |
| 37 | "turn the driver side up a few degrees" | Turned "a few" into +3 | Guessed an amount |

Not failures: on 38 to 40 ("rear", "back seats") Haiku answered in words instead of calling the tool, said there is
no rear zone, and offered the stated amount for a front zone. All 9 replies were read and graded correct
([decision](decisions.md#2026-12-11-haiku-text-replies-read)).

## Causes, counted

| Reader | Cause | Commands | Runs | Outcome | Did the validator stop it? |
|---|---|---|---|---|---|
| Keyword list | Direction word not on the list | 3 | 9 | False refusal | Not needed (nothing carried out) |
| Keyword list | Both sides named | 3 | 9 | False refusal | Not needed |
| Keyword list | Amount without a number word | 2 | 6 | False refusal | Not needed |
| Keyword list | "Rear passenger" read as "passenger" | 1 | 3 | False Execute | No: in range |
| Haiku | Guessed an amount | 4 | 12 | False Execute | No: in range |
| Haiku | Guessed a zone | 1 | 3 | False Execute | No: in range |

## What it shows

- **The two readers fail in opposite ways.** The keyword list fails on wording it doesn't know, and 8 of its 9
  failing commands are refusals: safe, but the driver gets nothing. Haiku fails when information is missing, and all 5
  of its failing commands are actions nobody asked for.
- **The validator stopped none of the failures that were carried out.** All four acted-on causes land inside 16 to
  28 °C. The validator checks whether an action is allowed, not whether it was asked for. (Its rejections in this eval
  were the out-of-range commands 21 to 28, which both readers proposed exactly as asked.)
- **A wrong action here is not a harmful one.** A guessed +1 stays in range; the problem is that the car did
  something the driver didn't say. False Executes are counted, not ranked by how bad they are.

## What each cause points to

| Cause | Likely fix | In v1? |
|---|---|---|
| Guessed an amount, guessed a zone | Tell Haiku when to send null, in the tool and field descriptions | Yes: the improvement loop (v2) |
| Same | Check the proposal against the command text (no number said, so no amount allowed) | No: the validator would need the driver's words. Noted for the write-up. |
| Same | Ask the driver "by how much?" or "which side?" | No: needs a conversation |
| Keyword list causes | A longer word list | No: the baseline was fixed on 2026-12-01 and stays frozen |

## After v2

The improvement loop acted on the two Haiku causes by telling the model when to send null
([results](../README.md#what-failed-and-the-one-change)). Guessed amounts (34 to 37) are gone: v2 sent a null change in every
trial. The guessed zone (33) is reduced, not gone: one of three v2 trials still picked the driver. The keyword list
causes are unchanged, since the baseline stays frozen.
