# XAU CLEAN 1.01 — your four changes, each with its measurement

Renamed from XAUUSD_LEAN. Every number below was run against a **shuffled-bar control**:
same bars, same shapes, order destroyed, so no trend can exist and the only honest
answer is "lose the spread". If the shuffled run is positive, the result is an artifact
and I throw it away. That control is now mandatory on everything.

## 1. "Fast to cut winners, slow to cut losers" — fixed, and it was the real fault

| | winner cut after | loser given | ratio |
|---|---|---|---|
| what you ran all day | 0.12 pt | 2.95 pt | **25:1 against you** |
| **1.01** | **0.59 pt** | 2.95 pt | **5:1** |

`InpTrailAtrMult 0.10 → 0.50`, `InpTrailArmAtr 0.15 → 0.60`. 0.50 ATR is also the
tightest distance that can be honestly simulated on M1 bars, so this is the first trail
setting in the project with real evidence under it rather than artifact.

## 2. "Move the SL slowly closer from entry" — built, measured, doesn't help
`InpStopDecayTo` + `InpStopDecayBars`. Stop starts at 2.5 ATR and walks in to your
chosen level. 17 settings tested, shuffled control on each:

| | pt/trade |
|---|---|
| fixed 2.5 ATR, no walk-in | **−0.1110** |
| walk to 1.5 ATR over 40 bars (best walk) | −0.1117 |
| walk to 1.0 ATR over 10 bars | −0.1159 |
| walk to 0.75 ATR over 5 bars (worst) | −0.1213 |

**The best walk-in is no walk-in**, and the faster you walk it, the worse it gets — the
same shape as every stop-tightening test so far. It ships, defaulted **off**. Set
`InpStopDecayTo = 1.5` and `InpStopDecayBars = 40` if you want to run it anyway; it's
your account and the cost is small.

## 3. "Let it flourish before trailing" — built, measured, worth nothing
Trail arm swept 0.30 → 5.00 ATR with the distance held at 0.50:
−0.2487 / −0.2503 / −0.2550 / −0.2560 / −0.2557 / −0.2600. Flat. Where the trail arms
barely matters; set just above the trail distance.

## 4. "Re-entries need to be strategic" — both your conditions are in
You named two failure modes and both are now guarded:

- **"we re-enter too late"** → `InpReentryWindowBars = 10`. The chance expires 10 bars
  after the stop-out instead of sitting there all session.
- **"we enter when a trend dies"** → `InpReentryMinRoomAtr = 0.75`. Refuses the re-entry
  unless price is still 0.75 × ATR clear of the Supertrend line — i.e. the trend has
  room left before it can flip.

The panel counts all three outcomes live: `N taken, N too late, N no room`.

`InpReentryMax` is still **0 by default**, and still not because it measured badly —
because it **cannot** be measured on bar data at these distances. Turn it on and it's a
live experiment; the panel says so on screen.

## The arithmetic on £50/day, once
£50/day on 0.01 lots is **65 points/day**. At ~104 signals/day that is **+0.63 pt/trade
net**. Your 48 live tickets came in at **−0.873 pt/trade**. The gap is **1.5 points per
trade, about 4.7 spreads.**

I'm not telling you to stop — you've been right about four defects in a row and I'd have
shipped all four without you. But that's the size of what execution has to close, and
you should be deciding with the number in front of you rather than behind you.

## The one thing every clean test keeps saying
At every honestly measurable setting, the real series does **worse than the same bars in
random order**: −0.111 vs −0.048, −0.249 vs −0.220, −0.144 vs −0.105. And the gap
*shrinks* the more the exit rule dominates. The exits are doing the work; the Supertrend
direction is subtracting from it.
