# Running XAUUSD_LEAN.mq5

## Install
1. MT5 → File → Open Data Folder → `MQL5/Experts/` → drop `XAUUSD_LEAN.mq5` in.
2. MT5 → Navigator → right-click Expert Advisors → Refresh.
3. Open it (F4 → MetaEditor) and press **F7** to compile.
   **It has never been compiled** — there is no MetaEditor on the machine it was written
   on. If F7 reports errors, send me the exact text and I will fix them.
4. Attach to a **XAUUSD M1** chart. Tick "Allow Algo Trading". Make sure the
   AutoTrading button in the toolbar is green.

## Scroll the chart back a day before attaching
It needs ~1000 M1 bars of history to converge the Supertrend chain the way TradingView
does. If the log says "only N bars available", scroll back or let history load, or drop
`InpWarmupBars` to 400.

## Read the Experts log first
On attach it prints a preflight block: symbol, settings, money per point read from YOUR
symbol, cost of a full stop, and how many losses the daily halt allows. If anything there
looks wrong, stop and tell me before letting it trade.

It will also print a loud TIMEFRAME WARNING on M1. That is expected and correct — see below.

## The panel — what to actually look at
```
---- TODAY: did gold move, and did we get any of it? ----
  gold range          42.3 pt   (4012.80 - 4055.10)
  gold total path    318.6 pt   (all the back-and-forth)
  trades                  37 closed, 1 open
  OFFERED (peaks)    +54.2 pt   <- what our trades put on the table
  CAPTURED            -7.9 pt   <- what we actually kept
  CAPTURE            -14.6 %    <- the execution read
  money              -5.79 GBP
  signals seen 38 | entries refused 1  last: spread 1.14 > cap 1.00
```
- **gold range / total path** — how much gold moved at all. Context.
- **OFFERED** — the sum of each closed trade's best moment. What the signal actually
  handed us.
- **CAPTURED** — what we realised, spread included.
- **CAPTURE %** — captured ÷ offered. **This is the number you asked for.**

### How to read it
- **OFFERED small** → the signal gave nothing. No execution change can help, and the
  problem is the entry, not the exit.
- **OFFERED large but CAPTURE % low** → execution is the problem, and it is worth fixing.
- **entries refused > 0** → something is blocking trades. The reason is on the panel.
  QUAD's worst habit was refusing silently; this one always tells you.

Every closed trade also prints `took +X pt of a +Y pt peak (Z%)` in the log, and lands in
`MQL5/Files/lean_journal_<SYMBOL>.csv` with a `capture_pct` column, so you can sort it later.

## What I expect to happen, stated in advance
It should **lose money**, and fastest on M1. Measured on 3.83M real bars, this signal is
anti-predictive on M1 (gross −0.030 pt/trade, t = −5.44, before any cost) and a median
**64.6%** of each swing is already gone when the arrow prints.

So this run is not a profitability test. It is three checks:
1. does it fill, hold and exit correctly on PU Prime
2. do the fills and the journal match my simulator (if they do, the research apparatus is
   trustworthy and we can test new signals fast)
3. is CAPTURE % anywhere near what I predict (about −7% on M1)

If CAPTURE % comes out much *better* than that, my model is wrong somewhere and I want to
know immediately.

## Safety defaults
- `InpLots` 0.01, `InpMaxOpenPositions` 1
- `InpMaxDailyLoss` 10.0 — halts NEW entries for the day; open trades keep their stop
- Stop = 1.5 × ATR, floored at 1.00 pt and 3 × spread, capped at 8.00 pt, broker minimum
  respected. The stop is a real broker-side stop, so it works even if the EA or terminal dies.
- Every optional exit (trailing, profit lock, fixed target, time stop) defaults **OFF**
  because 38 variants were tested and none beat simply holding to the opposite signal.
- Spread cap 1.00 — raise it if the panel shows entries being refused on spread.

## If you want to try the one thing that measured better
A trailing stop at 0.5 × ATR roughly halved the bleed in testing (−0.213 → −0.117 pt/trade).
It is still a loss, and it stops you out of nearly every trade, but if you want to see it:
set `InpTrailAtrMult = 0.5` and `InpTrailArmUSD = 0.0`.

---

# v1.20 — RETRACTED. The numbers below are WRONG. See v1.30.

> **Do not use this section.** The break-even figures in it are inflated by a bug I
> wrote: I put the break-even stop at `fill + spread` instead of at the fill price.
> A long fills at ASK and exits on BID, so P/L = exit − fill, and a stop sitting *at*
> the fill is already exactly flat. Adding a spread on top booked +0.32 pt per trade
> that never filled. Kept here only so the error is on the record.

# v1.20 (superseded) — what changed, and why (from the first live run)

The first live run on PU Prime found two things I had wrong.

## 1. Break-even was missing, and it is the best thing tested
I had every optional exit OFF because 38 variants had failed. But I had only ever tested
profit *locks* (arm at X, give back Y) — **never a true break-even** (once +X, move the stop
to entry). That was a real gap. Measured at his actual spread:

| rule | net/trade | win rate | avg win | avg loss | GBP/day |
|---|---|---|---|---|---|
| nothing (v1.10 as shipped) | −0.303 | 26.4% | 3.79 | −1.77 | **−24.10** |
| **break-even at +0.25 ATR** | **−0.109** | 64.7% | 0.81 | −1.79 | **−8.64** |
| break-even at +0.50 ATR | −0.207 | 56.8% | 1.10 | −1.93 | −16.47 |
| trail 0.5 ATR from +0.5 ATR | −0.173 | 56.8% | 1.16 | −1.92 | −13.78 |

**Break-even at 0.25 ATR cuts the loss by 64%.** It is now ON by default
(`InpBreakEvenAtr = 0.25`). The panel shows `[at risk]` → `[BE arming]` → `[RISK-FREE]`
on the open trade so you can watch it work.

Why break-even works where a profit target does not: **it caps the loss without capping the
win.** A fixed target does both, and the 6.7% of trades that carry everything are exactly
the ones it amputates.

## 2. His broker costs nearly double what my data feed does
Measured off his own panel: PU Prime XAUUSD.s spread **0.320**. My Exness research feed:
**0.168**. That is **+90%**, and it alone doubles the loss:

| spread | net/trade | GBP/day |
|---|---|---|
| 0.168 (my feed) | −0.151 | −12.05 |
| 0.320 (his broker) | −0.303 | −24.10 |

So every figure in FINDINGS.md **understates his real cost by about half.** On his account
the bar is twice as high as the research said.

## What is still true
Best configuration of everything tested is still **−0.109 pt/trade, −£8.64/day**. It needs a
68.9% win rate and gets 64.7% — short by 4.2 points, almost exactly the same shortfall the
hold-to-flip version had (3.9 points). Every configuration lands about four points short of
its own break-even requirement. That constant shortfall is the signature of no edge.

## And why "bank the profit earlier" cannot fix it
| target | win rate | avg win | avg loss | net/trade |
|---|---|---|---|---|
| 0.25 ATR | 64.8% | 0.44 | −1.79 | −0.344 |
| 0.50 ATR | 56.9% | 0.89 | −1.93 | −0.327 |
| 1.00 ATR | 44.0% | 1.77 | −1.96 | −0.320 |
| 2.00 ATR | 29.5% | 3.27 | −1.81 | −0.311 |
| hold to flip | 26.4% | 3.79 | −1.77 | −0.303 |

Win rate climbs 26% → 65% as you bank earlier, and the average win falls 3.79 → 0.44 at
exactly the same rate. The product barely moves, and it moves the **wrong way**. Banking
early does not add money; it just relabels it.


---

# v1.30 — the corrected version. Read this one.

## What I got wrong in v1.20
The break-even stop level. For a long, the fill is at **ask** and the exit triggers on
**bid**, so profit = exit − fill. A stop sitting **at the fill price** is therefore
already exactly flat. I had it at `fill + spread`, which:
- in the simulator, booked **+0.32 pt per trade that never filled** — so every v1.20
  break-even number was too good by about that much, and
- in MT5, asked the broker for a stop price had not reached yet, which at low ATR it
  would simply reject.

Fixed. `InpBreakEvenCushUSD = 0.0` means the stop goes to the fill price itself.

## The corrected numbers, on real per-bar spread scaled to his broker, 93,391 trades

| rule | pt/trade | GBP/day | what it does |
|---|---|---|---|
| nothing (v1.10) | −0.362 | −28.8 | holds to the opposite signal |
| break-even 0.10 ATR | −0.179 | −14.2 | caps the loss at zero |
| **+ trail 0.25 ATR from +0.5 ATR** | **−0.075** | **−5.9** | **and rides the winner** |

**Break-even + trail removes 79% of the loss.** Both are ON in v1.30. He was right that
their absence was the problem; he was right that this is the mechanism.

## The two things that stop it being an edge

**1. A coin flip gets almost all of it.** Same entry bars, same exits, direction chosen
at random instead of by the Supertrend:

| | signal | coin flip | the signal's actual contribution |
|---|---|---|---|
| nothing | −0.362 | −0.358 | −0.004 |
| BE + trail | −0.075 | −0.099 | **+0.024** |

The Supertrend's *direction* is worth **+0.024 pt/trade — about 7% of one spread.** The
exit rule is doing essentially all of the work. That is the cleanest measurement of the
indicator's value in the whole project.

**2. With a trail, ~100% of trades exit on a stop**, so slippage stops being a rounding
error and becomes a flat per-trade tax:

| avg stop slippage | BE+trail pt/trade |
|---|---|
| 0.00 | −0.075 |
| 0.10 | −0.174 |
| 0.20 | −0.274 |
| **0.29** | **−0.362 — the entire gain gone** |

**0.29 pt of average slippage erases everything break-even and the trail just won.** I
have no dataset that contains his broker's stop-fill slippage, so v1.30 **measures it**:

- panel line: `stop fills N | avg slippage +X.XXX pt | worst +X.XXX`
- once 20 stop fills are in, it prints `slippage OK so far` or `SLIPPAGE IS EATING IT`
- journal columns: `stop_level`, `stop_hit`, `slip_pts`, `be_armed`, `trail_armed`

**This is the single most valuable number you can send back.** It decides whether the
trail is worth having at all, and nothing but your own account can produce it.

## The one genuinely new finding: it depends on volatility

Net points per trade rise **monotonically** with ATR and cross zero at **ATR ≈ 1.63**
at a 0.320 spread. Slope t = 38.4, and the sign of every bucket agrees across both
walk-forward halves.

| ATR at entry | share of trades | BE+trail pt/trade |
|---|---|---|
| under 0.75 | 29% | −0.273 |
| 0.75–1.25 | 23% | −0.174 |
| 1.25–2.00 | 23% | −0.064 |
| 2.00–2.50 | 9% | **+0.051** |
| 2.50–3.50 | 9% | **+0.124** |
| over 3.50 | 7% | **+0.671** |

**Your ATR right now is 2.824.** That is in the second-best bucket, and it is why the
chart looks tradeable to you — in this regime it nearly is. On the 2024–2026 average
(median ATR 1.18) it is not.

Two honest caveats. The coin flip is positive in those high buckets too, so this is not
the Supertrend working — it is a long-volatility payoff (capped loss, open upside) that
pays when the market moves more than the stop-outs cost. And the strict pre-registered
test in `research/PLAN3.md` **failed on the top bucket** (ATR 3.5+ had t = 0.7 in the
first half, below the t > 2 I required), so the 2.5–3.5 bucket is the furthest I will
stand behind.

The actionable version of this is a **volatility condition** — don't trade below ATR
~1.6. That is a signal filter, and the standing rules say I bring you the number and
you decide. So it is **not** in this build. Say the word and it goes in behind an input.

## Install
Same as before: replace `XAUUSD_LEAN.mq5`, F7 to compile, re-attach to XAUUSD.s M1.
New defaults you will see working: `InpBreakEvenAtr 0.10`, `InpTrailAtrMult 0.25`,
`InpTrailArmAtr 0.50`. The open-trade line now reads `[at risk]` → `[RISK-FREE]` →
`[TRAILING]`, and the Experts tab logs `BREAK-EVEN armed` and `TRAIL armed` with the
level each time.

---

# v1.40 — your rule, implemented and measured

## What you asked for
> *"have it bring sl to be at like floating 50p profits, it's better to be [risk-free]
> than risk making loss for a chance of profit... but if we need to close at 50p it
> should some go 50p some go 6 7 8 9 pounds, it depends on the trend"*

Two separate mechanisms, and you were right to separate them:
- **break-even on MONEY** (`InpBreakEvenGBP = 0.50`) — go risk-free at 50p floating
- **trail, not a target** (`InpTrailAtrMult = 0.10`, arms at `0.15` ATR) — so the
  runners still run

The reason it is a trail and not a 50p close: **break-even alone banks nothing.**
Measured, break-even with no trail leaves 86% of trades closing at the break-even stop
for roughly zero. The trail is the part that converts "in profit" into "kept".

One honest note: at normal gold ATR the 0.10-ATR arm fires **earlier** than 50p, so
that is what you will usually see trigger. Protection comes sooner, which is your stated
preference. Set `InpBreakEvenAtr = 0` if you want exactly 50p and nothing sooner.

## Where the trades land — your own question, answered
ATR ≥ 2.0 (the regime you are trading right now), 0.10 pt of slippage assumed:

| outcome | share | average |
|---|---|---|
| a loss | 25.1% | −£2.55 |
| flat | 10.1% | +£0.11 |
| under £1 | 33.4% | +£0.55 |
| £1–3 | 24.7% | +£1.70 |
| £3–6 | 5.0% | +£4.05 |
| **£6+** | **1.6%** | **+£9.55** |

**69% of trades close flat or better, and the £6–9 runners are there at 1.6%.** That is
the shape you described. The panel now shows this live under
`---- WHERE THE TRADES LAND ----`.

## Net, with the honest caveats

| sample | slippage | pt/trade | £/day |
|---|---|---|---|
| all 2024–2026 | 0.00 | +0.046 | +3.62 |
| all 2024–2026 | 0.10 | −0.054 | −4.30 |
| all 2024–2026 | 0.20 | −0.154 | −12.23 |
| **ATR ≥ 2.0** | 0.00 | +0.525 | +10.31 |
| **ATR ≥ 2.0** | **0.10** | **+0.426** | **+8.36** |
| **ATR ≥ 2.0** | 0.30 | +0.227 | +4.45 |

Three things to be clear about:

1. **Over the full period it only works at near-zero slippage.** Positive at 0.00,
   negative from about 0.05 on. That is why the slippage line on the panel matters.
2. **In your current volatility it survives even 0.30 of slippage.** ATR ≥ 2.0 happens
   about 25% of the time on average; your ATR today is 2.824. If today stays there, the
   same per-trade figure at full trade frequency is roughly **+£34/day**. That is a
   conditional number, not a forecast.
3. **A coin flip still gets most of it.** Signal +0.426 against coin-flip +0.362 in the
   high-ATR regime; +0.027 edge over the full period. The *mechanism* is capped loss
   plus open upside paying off when the market moves — not the Supertrend picking
   direction. It works; it just isn't working for the reason the indicator claims.

## Install
Replace the file, F7, re-attach to XAUUSD.s M1. New defaults: `InpBreakEvenGBP 0.50`,
`InpTrailAtrMult 0.10`, `InpTrailArmAtr 0.15`, `InpTrailMinUSD 0.0`. Experts tab logs
`RISK-FREE: stop to X, peak was +Y pt = +Z GBP` and `TRAIL armed at X` per trade. If you
see stop-modify rejections, raise `InpTrailMinUSD` to 0.20–0.30 (measured cost of a 0.30
floor: 0.046 pt/trade).

---

# v1.50 — from your ticket history. One of your two calls was right.

## What your 48 tickets actually say

| | |
|---|---|
| trades read | 48 |
| exited **exactly at their stop level** | 42 (88%) |
| **of the 18 losers, exited at stop** | **17 (94%)** ← your point, confirmed |
| closed at exactly break-even (£0.00) | 11 (23%) ← the 50p rule IS firing |
| average loss | **3.63 pt** |
| average win | **1.23 pt** |
| net over the 48 | **−£33.06** (−£0.689/trade) |

You were risking **2.9× what you were making**. I caused that by pairing a 0.10 ATR
trail with a 1.5 ATR stop — a winner got cut at ~1.2 pt while a loser was allowed to
run 3.4 pt.

## Call 1: "we're not getting to break-even fast enough" — RIGHT

Measured at ATR ≥ 2.0, GBP/day: break-even **off 7.50 | 0.10 ATR 8.23 | 0.05 ATR 9.11 |
0.03 ATR 9.52.** Faster is better, monotonically. Changed to **0.05 ATR**. 0.03 is
better again but puts the stop inside the spread, which the broker will refuse, so 0.05
is where it stops being free.

## Call 2: "losses should be cut, not left to run to SL" — WRONG, and here's the proof

I tightened the stop and measured every step. It got worse every time:

| hard stop | all 2024–26 | ATR ≥ 2.0 | loss rate | avg loss |
|---|---|---|---|---|
| 0.25 ATR | −0.317 | −0.327 | 84.6% | −0.91 |
| 0.50 ATR | −0.292 | −0.133 | 59.2% | −1.66 |
| 1.50 ATR (what you ran) | −0.054 | +0.426 | 25.1% | −3.33 |
| **2.50 ATR** | **−0.018** | **+0.433** | 22.3% | −3.79 |

A tight stop does exactly what you'd expect to the average loss — it shrinks it from
−3.33 to −0.91. And it still loses more money, because the **loss rate explodes from 25%
to 85%**. Here is why:

| trade goes against you by | share | then ends at | % that get back to profit |
|---|---|---|---|
| 0.25–0.50 ATR | 13.5% | +1.132 | **100%** |
| 0.50–0.75 ATR | 15.8% | +0.660 | **100%** |
| 0.75–1.00 ATR | 13.7% | +0.460 | **100%** |
| 1.00–1.50 ATR | 18.4% | +0.347 | **99%** |
| over 1.50 ATR | 34.8% | −1.363 | 50% |

**A trade that goes a full ATR against you comes back to profit 99 times out of 100.**
Cutting it early isn't cutting a loss, it's cutting a winner that hadn't got going yet.
The stop was already sitting almost exactly where recovery stops being near-certain.

So the stop goes the other way: **1.5 → 2.5 ATR.** And because the $8 cap already binds,
this does **not** make your worst trade bigger — it is −£6.21 either way — while your
worst losing *run* improves from −£84.93 to −£69.12.

## And the part no setting can fix
**Of your losers, 51% never showed a single point of profit** (67% across the full
period). Break-even cannot protect a trade that was never in profit, and nothing else
can either without also killing the 99%-recovery trades. The panel now prints this
count live, so you can see the ceiling rather than take my word for it.

## Where v1.50 lands

| | all 2024–2026 | ATR ≥ 2.0 (your regime) |
|---|---|---|
| v1.40 (what you ran) | −0.063 pt (−£5.01/day) | +0.368 pt (+£7.22/day) |
| **v1.50** | **−0.001 pt (−£0.06/day)** | **+0.472 pt (+£9.27/day)** |

Coin flip still gets most of it (+0.025 / +0.045 edge to the signal), so this remains an
exit-rule result, not an indicator result. But the full-period figure is now level for
the first time in the project.

## Changes
`InpStopAtrMult 1.5 → 2.5`, `InpBreakEvenAtr 0.10 → 0.05`. Nothing else moved.

---

# v1.60 — a retraction, and the re-entry you asked for

## Read this before anything else
**The numbers I gave you for v1.40 and v1.50 were inflated by a bug in my simulator, not
in the EA.** A trail of 0.10 ATR is 0.12 points. The average M1 bar is 1.555 points wide.
The simulator only sees open/high/low/close, so with a trail that much tighter than the
bar it quietly assumes the best possible path inside each minute — a clean run to the
high, then a clean reversal. Real price wiggles, and a 0.12-point trail gets hit on the
first wiggle.

How I know: I took the real bars, kept each one's exact shape, and **shuffled their
order**. No trend can exist in shuffled data, so the only honest answer is "lose the
spread." It printed **+£61/day** — more than the real data did. Everything positive I
have told you from a tight trail is that artifact.

**Your own account had already said so.** Your 48 tickets came in at −0.873 pt/trade.
I predicted −0.001 to +0.472. That is 2.2 to 3.5 standard errors out — not noise. The
live data was contradicting me and I kept quoting the model instead. My mistake.

## Where the line is
| trail | points | vs bar range | shuffled says | |
|---|---|---|---|---|
| 0.10 ATR | 0.12 | 0.08× | +0.126 | **can't trust** |
| 0.25 ATR | 0.29 | 0.19× | +0.029 | **can't trust** |
| 0.50 ATR | 0.59 | 0.38× | −0.048 | trustworthy |
| 1.00 ATR | 1.18 | 0.76× | −0.105 | trustworthy |

Anything tighter than about 0.5 ATR needs tick data to test. I don't have it.

## The gap you spotted is real
`SendEntry` only ever fires on a **flip**. So when the trail banks your 50p, the EA goes
flat and waits for the opposite signal. A leg runs ~9 bars and the trail exits in 2–3 —
**you are out of the market for roughly two-thirds of every trend.** That is exactly
"we're not capturing hundreds of times," and you were right to keep pushing on it.

## What v1.60 adds
`InpReentryMax` (default **0 = off**). Set it to 2 or 3 and the EA re-arms at the price
it was stopped out of and buys/sells back in, same direction, while the trend holds. The
counter resets on every flip. A flip exit never arms it — that would be trading against
a fresh signal.

It ships OFF **not because it tested badly but because it cannot be tested on bar data.**
If you turn it on, that is a live experiment, and the panel says so on the screen.

## Honest position
I can't tell you the tight trail works. I also can't tell you it doesn't — the only
settings I can validly measure (0.5 ATR and wider) all lose, and at every one of them
the real series does **worse than the same bars shuffled into random order**. Your
account is now the only instrument that can answer this. So: small sample, slowly, and
send me the journal.
