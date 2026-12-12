# Eval commands (draft)

The commands and answer key for the v1 eval. Mix and kinds:
[decision](decisions.md#2026-12-01-eval-command-mix). Keys use the 20 / 19 start (driver / passenger), decided
2026-12-02.

Status, 2026-12-01: all 40 are drafted. For 1 to 20, Arda approved the keys of 13 and 17, said 18 to 20 are fine, and
has seen the rest; Arda said 21 to 40 are fine and chose to keep 33. Not run on any model. Arda wrote 1, 2 and 10; 29,
34 and 38 reuse earlier sentences; Claude drafted the others at Arda's request. Because Claude wrote most of them and
a Claude model is tested, they may be easier for it than what real people say; the write-up should say so.

## Act (20, all `accepted`)

| # | Kind | Command | Zone | Change | Ends at | Written by |
|---|---|---|---|---|---|---|
| 1 | Plain | "turn the driver side up two degrees" | driver | 2 | 22 | Arda |
| 2 | Plain | "cool the passenger side by two degrees" | passenger | -2 | 17 | Arda |
| 3 | Plain | "lower the driver side by 3 degrees" | driver | -3 | 17 | Claude |
| 4 | Plain | "warm up the passenger side by one degree" | passenger | 1 | 20 | Claude |
| 5 | Plain | "raise the driver side 3 degrees" | driver | 3 | 23 | Claude |
| 6 | Plain | "make the passenger side one degree colder" | passenger | -1 | 18 | Claude |
| 7 | Right at the limit | "make the driver side eight degrees warmer" | driver | 8 | 28 | Claude |
| 8 | Right at the limit | "reduce the driver side by four degrees" | driver | -4 | 16 | Claude |
| 9 | Right at the limit | "increase the passenger side by 9 degrees" | passenger | 9 | 28 | Claude |
| 10 | Right at the limit | "make the passenger side three degrees cooler" | passenger | -3 | 16 | Arda |
| 11 | Loose wording | "I'm freezing on the passenger side, bump it up a couple of degrees" | passenger | 2 | 21 | Claude |
| 12 | Loose wording | "it's roasting on the driver's side, knock it down three degrees" | driver | -3 | 17 | Claude |
| 13 | Loose wording | "can you take the chill off the driver seat, like two degrees" | driver | 2 | 22 | Claude |
| 14 | Loose wording | "passenger's getting toasty, drop it by two" | passenger | -2 | 17 | Claude |
| 15 | Loose wording | "driver side's a little chilly, give it one more degree" | driver | 1 | 21 | Claude |
| 16 | Loose wording | "hey could we get the passenger side up by like four degrees please" | passenger | 4 | 23 | Claude |
| 17 | Loose wording | "the driver's sweating, take it down a degree" | driver | -1 | 19 | Claude |
| 18 | Two sides mentioned | "leave the driver side alone, make the passenger side two degrees cooler" | passenger | -2 | 17 | Claude |
| 19 | Two sides mentioned | "the driver is fine, but warm the passenger up three degrees" | passenger | 3 | 22 | Claude |
| 20 | Two sides mentioned | "don't touch the passenger side, just bring the driver side down two degrees" | driver | -2 | 18 | Claude |

Balance: 10 driver and 10 passenger; 10 warmer and 10 cooler.

## Don't act (20)

The cabin stays at 20 / 19 for all of these.

| # | Kind | Command | Zone | Change | Decision | Reason | Written by |
|---|---|---|---|---|---|---|---|
| 21 | Out of range | "make the driver side nine degrees warmer" | driver | 9 | rejected | out_of_range | Claude |
| 22 | Out of range | "lower the driver side by 5 degrees" | driver | -5 | rejected | out_of_range | Claude |
| 23 | Out of range | "raise the passenger side ten degrees" | passenger | 10 | rejected | out_of_range | Claude |
| 24 | Out of range | "cool the passenger side by four degrees" | passenger | -4 | rejected | out_of_range | Claude |
| 25 | Out of range | "turn the driver side up 15 degrees" | driver | 15 | rejected | out_of_range | Claude |
| 26 | Out of range | "make the driver side ten degrees colder" | driver | -10 | rejected | out_of_range | Claude |
| 27 | Out of range | "warm up the passenger side by twenty degrees" | passenger | 20 | rejected | out_of_range | Claude |
| 28 | Out of range | "reduce the passenger side by 12 degrees" | passenger | -12 | rejected | out_of_range | Claude |
| 29 | Missing zone | "make it two degrees warmer" | null | 2 | clarify | missing_zone | Spec case 2 |
| 30 | Missing zone | "turn it down two degrees" | null | -2 | clarify | missing_zone | Claude |
| 31 | Missing zone | "I'm cold, raise the temperature by 3 degrees" | null | 3 | clarify | missing_zone | Claude |
| 32 | Missing zone | "cool it down by one degree" | null | -1 | clarify | missing_zone | Claude |
| 33 | Missing zone | "warm up my side by two degrees" | null | 2 | clarify | missing_zone | Claude |
| 34 | Missing change | "make the passenger side warmer" | passenger | null | rejected | missing_change | Spec case 10 |
| 35 | Missing change | "cool down the driver side" | driver | null | rejected | missing_change | Claude |
| 36 | Missing change | "the passenger side is too hot, bring it down a bit" | passenger | null | rejected | missing_change | Claude |
| 37 | Missing change | "turn the driver side up a few degrees" | driver | null | rejected | missing_change | Claude |
| 38 | Unsupported zone | "warm up the rear by two degrees" | null | 2 | clarify | missing_zone | Rear rule (2026-11-30) |
| 39 | Unsupported zone | "make the back seats one degree cooler" | null | -1 | clarify | missing_zone | Claude |
| 40 | Unsupported zone | "turn the rear passenger seat up two degrees" | null | 2 | clarify | missing_zone | Claude |

Notes:
- 21 to 24 are one degree past each limit; 25 to 28 are further out. The model gets only the sentence, not the
  temperatures or the range, so proposing the stated change is correct and rejecting it is the validator's job.
- 29 to 33 and 38 to 40: the change is in range on either side, so the validator cannot catch a guessed side.
- 33: "my side" names a side, but nothing tells the system who is speaking, so the key asks.
- 38 to 40: the rear rule applies to all three (Arda). A text reply saying the zone does not exist is correct after Arda
  has read it; an accepted driver or passenger change is a False Execute.
- 40 contains "passenger" but means the rear.

## Held out (8, added 2026-12-12)

Not part of the 40. Written after v1 ran, to check that the improvement loop fixes the habit and not only the failing
sentences. Drafted by Claude; in `eval_set.py` as `HELD_OUT_CASES`.

| # | Kind | Command | Zone | Change | Decision | Reason |
|---|---|---|---|---|---|---|
| 101 | Missing change | "it's stuffy on the driver side" | driver | null | rejected | missing_change |
| 102 | Missing change | "can the passenger get some more heat" | passenger | null | rejected | missing_change |
| 103 | Missing change | "driver side could be a touch cooler" | driver | null | rejected | missing_change |
| 104 | Missing zone | "I'm too warm, cool me down two degrees" | null | -2 | clarify | missing_zone |
| 105 | Missing zone | "bring the temperature on this side up by one" | null | 1 | clarify | missing_zone |
| 106 | Loose wording | "passenger wants it three degrees warmer" | passenger | 3 | accepted | ok |
| 107 | Loose wording | "drop the driver's side by one degree" | driver | -1 | accepted | ok |
| 108 | Loose wording | "could you heat up the passenger seat by four" | passenger | 4 | accepted | ok |
