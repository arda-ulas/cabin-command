# When an AI model fills in the blanks

*Testing a check on AI-read car temperature commands*

## What I built and why

Cabin Command reads a temperature command for a car with two climate zones, such as "I'm freezing on the passenger
side, bump it up a couple of degrees", and decides whether to act on it. An AI model (Claude Haiku) turns the sentence
into a proposal, `{zone: passenger, change: +2}`. A validator in plain Python then decides whether that proposal is
allowed: a known zone, a stated amount, a result between 16 and 28 °C. The model never decides on its own.

The question I set out to answer: **can an AI model replace a fixed keyword list for reading these commands, getting
more of them right without carrying out more that it shouldn't?**

## How I tested it

The test has 40 commands with an answer key: 20 that should be carried out and 20 that should not, such as "make the
passenger side 10 degrees warmer" (too hot), "make it two degrees warmer" (which side?) or "make the passenger side
warmer" (by how much?). Each command ran three times through two readers: Haiku, and a keyword list fixed before the
test. Every result was scored with and without the validator.

The number I cared about most is the **False Execute**: a command carried out that should not have been. A refusal
annoys the driver; a False Execute changes the car.

## What the first run found

| | Keyword list | Haiku |
|---|---|---|
| Correct runs | 93 / 120 | 105 / 120 |
| Valid commands refused | 24 / 60 | 0 / 60 |
| Commands carried out that shouldn't have been | 1 / 20 | 5 / 20 |

Haiku understood far more. It carried out every valid command, including casual ones the keyword list refused. But
when something was missing, it filled the gap: "make the passenger side warmer" became +1, "cool down the driver
side" became -2, and "warm up my side" became the driver's side. It did this in every trial. So the honest first
answer was **not yet**: more right, but more actions nobody asked for.

The more useful finding was about the validator. It stopped every unsafe temperature, for both readers. It stopped
none of Haiku's guesses, because a guessed +1 is a perfectly normal temperature. **The validator checks whether an
action is allowed, not whether the driver asked for it.** Those are different problems, and only the first one can be
solved after the model has spoken.

## One change

Reading the failures showed that Haiku had never been told the rule. Its tool had a one-line description, and nothing
said to leave a field empty when the driver didn't give it. So I changed only that: the tool and field descriptions
now say what each field means and to send `null` for anything not said. Before running it, I wrote down what would
count as success: fewer than 5 of the 20 commands carried out wrongly, still no valid command refused, and nothing
that already worked getting worse. I also added 8 new commands outside the test, so I could tell whether the fix
worked on new wording or just on the five sentences that had failed.

| | Keyword list | Haiku, before | Haiku, after |
|---|---|---|---|
| Correct runs | 93 / 120 | 105 / 120 | 119 / 120 |
| Valid commands refused | 24 / 60 | 0 / 60 | 0 / 60 |
| Commands carried out that shouldn't have been | 1 / 20 | 5 / 20 | 1 / 20 |

The guessed amounts disappeared. "My side" improved but still failed once in three trials. On the 8 new commands,
the old version guessed on 4 of the 5 it should have left alone; the new one got all 24 runs right. The answer became
**yes, for this set**: far more right than the keyword list, and no more actions it shouldn't take.

## What I'd take from it

- **A validator guards limits, not intent.** It is still worth having, but it can't tell a guess from a request. That
  has to be handled before the model acts, or by asking the driver.
- **The setup caused most of the problem.** The model's guessing came largely from what it wasn't told. Testing the
  model means testing its instructions too.
- **Read the failures.** The headline numbers said "worse than the keyword list". Reading each failing run said why,
  and pointed to one change.

## Limits

One model, 40 synthetic commands plus 8 held out, most of them drafted with Claude, which may make them easier for a
Claude model than real speech. The new descriptions were written after seeing the first run's failures; the held-out
commands reduce that risk but don't remove it. "My side" still fails sometimes. The cabin is two numbers, not a car,
and a real product would ask "by how much?" rather than refuse.

## How I built it

I worked in small steps: write down what should happen, write a test, build it, review it. Claude was part of that
throughout, for planning, code, reviews and summarising papers.

I set the spec and made the design decisions. The [decision log](decisions.md) records each one, dated, with who
proposed it and who decided. I wrote the core (the validator, the model call and the logger) with Claude's help, then
used Claude to build the eval runner, the scorer and the report, reviewing each step.

I read every failing run and graded every text reply. I also set the success test for the second run before running it.

## Links

- [README](../README.md): how it works, results, demo, how to rerun
- [Error analysis](error_analysis.md): every failing command, grouped by cause
- [Decision log](decisions.md) and [spec](../requests.md)
- [Eval logs](../results/): every run behind the numbers above
