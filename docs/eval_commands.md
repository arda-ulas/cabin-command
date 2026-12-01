# Eval commands (draft)

The commands and answer key for the v1 eval. Mix and kinds:
[decision](decisions.md#2026-12-01-eval-command-mix). Keys use the 20 / 19 start (driver / passenger), which is still
Claude's recommendation.

Status, 2026-12-01: the 20 "act" commands are drafted; Arda approved the keys of 13 and 17 and said 18 to 20 are fine,
and has seen the rest. The 20 "don't act" commands are not written. Not run on any model. Arda wrote 1, 2 and 10;
Claude drafted the others at Arda's request. Because Claude wrote most of them and a Claude model is tested, they may
be easier for it than what real people say; the write-up should say so.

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

Not written yet.
