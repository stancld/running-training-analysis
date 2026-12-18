# Training log

Dan's week-by-week training decisions, the record he and an agent work from. Dan plans
the training; the agent's job is to check it, not to write it: it brings the numbers
from `tl`, checks Dan's intentions against the guardrails and the plan, and says plainly
what fails and why. `tl/plan.py` holds the week-level numbers; this file holds Dan's
reasons for changing them and the days he settles on.

## How to use it

- **Date first.** Run `TZ=Europe/Prague date`; orbs run on UTC. Weeks run Monday to
  Sunday. The *close week* is the one that ended last Sunday, or the current one when
  today is Sunday; the *next week* starts on the following Monday. Find their plan rows
  in `tl/plan.py` and the actual numbers in `web/src/payload.json` (`today`, `cache`,
  `weeks`, `diary`, `plan`); run `uv run tl site` first when the cache is on this machine.
- **Dan decides, the agent checks.** Write down what Dan says he wants, in his words.
  Check it against R1 (week-over-week ≤ 1.25×), R2 (ACWR ≤ 1.44 against the 4 weeks before), R3, R4, R6 and the
  plan, and report the result with the numbers behind it. When something fails, say by
  how much and what would pass. Don't hand Dan a ready-made week he didn't ask for.
- **Numbers come from `tl`.** Quote actual hours, km and vert from `tl`, never estimate
  them. If a check disagrees with what Dan knows about his training, look at `tl`
  first: the log is how its numbers and guardrails get validated.
- **Plan changes.** When Dan changes a week, edit its row in `tl/plan.py` and record
  old → new with his reason under *Plan changes*.
- **Newest week on top.** One `##` section per week, headed by its Monday. Keep older
  sections as written; correct them with a dated line. **Open** lists what Dan hasn't
  decided yet.

## Template

```markdown
## Week of YYYY-MM-DD · plan wk N (Pn)

**Close week (YYYY-MM-DD):** actual run h / km / vert vs plan, long run, guardrail
flags, and how Dan felt about it.

**Dan's plan:** what Dan intends this week, in his words, with any day-by-day he fixes.

**Checks:** each guardrail and the plan row against Dan's plan: passes, or fails by how much.

**Plan changes:** `tl/plan.py` wk N run_h 6.5 → 5.0 (Dan's reason).

**Open:** what Dan hasn't decided yet.
```

## Week of 2026-12-14 · plan wk 16 (P3)

**Close week (7 Dec):** 6.87 h / 80.1 km / 1,440 m against 7.5 h / 80 km /
3,442 m. Longest run 125 min. No flags; 210 m/h was below the floor but
R3 applies only above 8 h. No report on how the legs felt.

**Dan's plan, 18 Dec:** he expects 2,000–2,500 m of running ascent in
most weeks. Use 300 m/h up to 8 h, then cap the target at 2,500 m. These
are planning estimates, not metres to make up. Keep hours, displayed km,
weekend formats, past weeks and the taper unchanged.

**Plan changes:** W16–17: 3,658 / 3,227 → 2,250 m each. W18: 3,658 →
2,100 m. W19–21: 3,873 / 3,873 / 3,442 → 2,400 m each. W22–27:
3,677–4,366 → 2,400 m at 8 h and 2,500 m above 8 h. P3 drops from
28,400 to 20,470 m rounded and P4 from 23,900 to 14,800 m.

**Checks:** using W12–15 actual hours and W16–27 estimates, R1 peaks at
1.14 (cap 1.25) and R2 at 1.12 (cap 1.44). R6 stays below 100 km and
this change adds no flat I/R. December through March is in the injury-risk window.

**Open:** R3 still requires 300 m/h above 8 h. At 2,500 m, W22 (8.5 h)
falls short by 50 m, W23 and W25 (9 h) by 200 m each, and W26 (9.5 h)
by 350 m. Revisit running hours before those weeks: 2,500 m covers 8 h 20 min.

## Week of 2026-12-07 · plan wk 15 (P3)

**6 Dec progression amendment:** Dan prefers holding mileage steady for several
weeks rather than repeatedly increasing it (his example: 75–85–90 then 70 km),
which he associates with injuries. He chooses 3×80 km in December, then 75 km,
then 3×85 km. Starting with the already agreed W15, the targets are:

| Week starting | Running km | Estimated run h | Previous km / run h |
|---|---:|---:|---:|
| 7 Dec | 80 | 7.5 | 80 / 7.5 |
| 14 Dec | 80 | 7.5 | 90.54 / 8.5 |
| 21 Dec | 80 | 7.5 | 79.89 / 7.5 |
| 28 Dec | 75 | 7.0 | 90.54 / 8.5 |
| 4 Jan | 85 | 8.0 | 95.86 / 9.0 |
| 11 Jan | 85 | 8.0 | 95.86 / 9.0 |
| 18 Jan | 85 | 8.0 | 85.21 / 8.0 |

Hours follow his recent 75 km / 7 h and 80 km / 7.5 h estimates, with about
8 h for 85 km, not a required pace. Preserve existing weekly climb targets
to display precision and bike/gym budgets, including W15's gym break below.
Total budgets change with running hours, without automatically filling removed
running time with more cycling. Dan can adjust hours or replace running load
with cross-training; this is not an extra training obligation. P3 total
692.90 → 645 km; no removed distance is redistributed into later weeks.
Weeks from 25 Jan onward are unchanged, not newly approved by this amendment.

**Progression checks:** under the estimated hours and projected W14 7 h,
the largest R1 in this sequence is 8 / 7 = 1.14 on 4 Jan, under 1.25.
Projected R2 remains below 1.44 (about 1.15 at most), conditional on actual
preceding hours. The 75 → 85 km step is 13.3%, not 6.25%; km and hour ramps
are different checks. R3 does not bind at 8 h or less; recheck if terrain
makes actual running longer. R6 passes at 75–85 km; no flat I/R is adopted.
All weeks remain in the Dec–Apr injury-risk window. Plateaus offer time to
adapt but are not proven safer for Dan; vert, quality and long-run concentration
can still increase load with constant km. The 14 Dec maximal test is a hard
effort and that week's other quality and long runs need a recovery review;
unchanged old session formats are not a direction to stack hard work.

**6 Dec amendment:** Dan chooses the proposed double long: Thursday 10 Dec,
2 h flat; Friday 11 Dec in the morning, 2.5 h on familiar terrain. Tuesday
uphill sprints, 80 km total, 2.5 h easy bike and no gym (a week off strength).
The weekend is focused on recovery before Monday 14 Dec VO₂max testing.
No additional hard treadmill or weighted hill workout is adopted. These are
Dan's chosen days, not a new agent-written daily schedule.

**Test preparation and concentration:** 4.5 h in the double is 60% of
the revised 7.5 h running estimate. Friday morning leaves roughly three days
before Monday's test, but does not guarantee fresh legs or an unaffected result.
Keep Friday conditional on Thursday's recovery; shorten or skip it for unusual
fatigue, local calf/Achilles discomfort or an altered stride. Do not force 80 km
by crowding mileage earlier or filling the recovery weekend. The weekly ratios
below remain conditional on W14's completed hours; they do not measure this
concentration or test readiness. No new completed-week data was pulled for this
amendment.

Dan intends to prioritise carbohydrates and use beetroot. Carbohydrate intake
supports refuelling, not a guarantee of muscular recovery; beetroot is not a
substitute for recovery. Check nitrate supplement use with the testing lab and
follow its food, supplement and exercise preparation instructions rather than
introducing a new test-day protocol.

**Plan changes, 6 Dec:** double-long durations open → Thu 2 h + Fri AM 2.5 h,
conditional on recovery; running estimate 8 → 7.5 h; bike 2 → 2.5 h;
gym 2 → 0 h; total 12 → 10 h. Dan also revises W14's running estimate to
7 h for 75 km. W13's published 75.2 km in 7 h supports these estimates:
about 5:35/km moving pace, compared with 5:36/km for W14 and 5:38/km for W15.
These are estimates, not pace prescriptions; terrain and fatigue can change
the time. Keep both distance and vert targets unchanged, and do not extrapolate
this pace into later hillier weeks. The plan after 14 Dec remains to be reviewed
in light of the maximal test.

**Revised checks, 6 Dec:** at W14 7 h and W15 7.5 h, W15 R1 is about 1.07
and R2 about 1.15 (W11–14: 6.15 / 6.04 / 7.00 / projected 7.00 h), both
within their unchanged caps. W14 would need at least 6 h for W15's 7.5 h
estimate to pass R1, not an instruction to fill hours. R3 does not bind at
7.5 h; R6 passes at 80 km; no flat I/R is adopted. December remains in the
injury-risk window. These replace the earlier 8 h projections below, not a
claim of verified W14 actuals or test readiness.

**3 Dec decision:** Dan: "This week I will have no double long. But next week
yes, and let's plan 80k for next week." W15 is 7–13 Dec: 80 km with a double
long. Durations and distribution remain Dan's to choose; no day-by-day plan.
Retain the existing 8 h running / 2 h bike / 2 h gym budgets (12 h total), with
running hours an estimate rather than a pace or time requirement. This does not
carry W14's treadmill session forward as an additional prescribed workout.

**Checks, conditional on W14:** at 7–7.5 h in W14, an 8 h W15 gives R1
1.14–1.07 (passes 1.25); W14 would need at least 6.4 h for that estimate to
pass, not an instruction to add running to earn the baseline. Using W11–13's
published 6.15 / 6.04 / 7.00 h and projected W14 7–7.5 h, R2 is approximately
1.22–1.20 (passes 1.44). Recheck against the completed W14 and actual running
time, especially if 80 km takes longer than 8 h. R3 only binds above 8 h and
then requires at least 300 m/h; the existing 3,442 m displayed target remains.
R6 passes at 80 km; no flat I/R is adopted. December is in the injury-risk
window. A double long changes the concentration of load even when weekly
ratios pass; do not automatically make it a bigger intensity week as well.

**Plan changes:** W15 derived 85.21 → fixed 80 km; double long retained but
the old 3:00+2:30 durations are left open. Together with W14's change below,
P3 total 703 → 692.90 km. Preserve the existing weekly vert targets to display
precision and do not redistribute the removed distance into later weeks.

**Open:** W14's completed load and symptoms; Friday's recovery decision;
the lab's preparation instructions and the plan after Monday's maximal test.

## Week of 2026-11-30 · plan wk 14 (P3)

**6 Dec estimate amendment:** Dan expects about 7 running hours for 75 km,
not 7.5 h. Total budget 12 → 11.5 h; bike 2.5 h and gym 2 h unchanged.
Against W13's 7.00 h, projected R1 is 1.00 and R2 about 1.23 against
W10–13's 3.54 / 6.15 / 6.04 / 7.00 h, both within their caps. R3 does not
bind at 7 h; R6 passes at 75 km. This supersedes the time estimates below;
completed W14 data has not been refreshed for this amendment.

**3 Dec decision:** Dan expects 75 km for both last week (W13, 23–29 Nov) and
this week (W14, 30 Nov–6 Dec), with no double long this week. His earlier
weekly choices remain: one strides session, one uphill-sprint session, one
uphill treadmill session, 2–2.5 h bike and 1–2 gym sessions. Monday's confirmed
8×10-second uphill sprints count as the sprint session. The treadmill replaces
the phase's hill workout rather than adding a weighted hill session on top.
Its effort and duration remain open. No day-by-day schedule is prescribed.

**Close week (2026-11-23):** the live payload generated 2 Dec at 02:56 UTC
records 7.00 h running / 75.2 km / 2,536 m, against Dan's 75 km / estimated
7 h target; 2.34 h bike. Longest run 140 min / 24.5 km / 1,129 m on Saturday.
R1 1.16 passes; R2 1.45 narrowly exceeds 1.44 and remains flagged. Dan reports
one main gym session. The cache contains 57 min WeightTraining plus 13 min
calf work, currently grouped as other, so the displayed zero gym is not evidence
that he skipped strength. Actual 75.2 km is not rewritten to match the target.

**Checks:** keep the existing 7.5 h running estimate, not a required time or
pace. Against W13's 7.00 h, R1 is approximately 1.07 (passes 1.25); R2 is
approximately 1.32 against W10–13's 3.54 / 6.15 / 6.04 / 7.00 h (passes 1.44).
R3 does not bind at 7.5 h; the existing 3,227 m displayed target remains.
R6 passes at 75 km. No flat I/R is adopted, and December is in the injury-risk
window. These volume checks do not measure the local calf/Achilles load from
sprints, uphill treadmill work and gym, or establish that the combination is safe.

**Plan changes:** W14 derived 79.89 → fixed 75 km. Replace the old 3:00+2:15
double-long format with Dan's weekly choices and explicit "No double long".
Retain 7.5 h running / 2.5 h bike / 2 h gym / 12 h total as planning budgets;
the bike/gym numbers are the upper end of Dan's ranges, not extra sessions.
W13's previously agreed 75 km target is included in this publication as well.

**Open:** treadmill effort and duration; recovery from the sprints; final W14
running hours before confirming W15's double-long load. The latest checked
snapshot is through 1 Dec, not a claim that later sessions have been refreshed.

## Week of 2026-11-23 · plan wk 13 (P2)

**3 Dec close-week amendment:** target confirmed at 75 km, actual 75.2 km /
7.00 h / 2,536 m (see W14's close-week review). Dan completed one main gym
session, not the two planned. Preserve the original decision below as history;
the 75 km target must not remain an unpublished local change.

**25 Nov decision:** Dan: "Let's plan 75km for this week to make it more
progressive. I may do some harder session on an uphill treadmill." This is W13
(23–29 Nov), not the W11 discussed earlier in this thread. Dan then confirmed:
"75k, 2x gym, 2x 1h bike. I can do strides and likely one harder session on a
treadmil in gym with uphills." Record one strides session and keep the harder
uphill session tentative. No day-by-day plan or treadmill dose is prescribed.

**Close week (2026-11-16):** latest published payload, built 24 Nov at 17:29 UTC,
records 6.04 h running / 70.7 km / 1,715 m climb, plus 1.99 h bike; no recorded
gym in that week. Longest run 124 min. W11 was 6.15 h / 70.0 km. The current
cache is through 24 Nov: W13 has 0.92 h / 10.0 km / 339 m running and 1 h bike.
Tuesday also has 57 min WeightTraining, currently classified as other rather
than gym; this is not evidence that no strength session occurred.

**Checks:** 75 km is approximately 6.1% above W12's 70.7 km, but below the
existing W13 target of 78.62 km. Keep the existing 7 h running budget as an
estimate, not a required pace or time to fill. At 7 h, R1 is approximately 1.16
against W12's 6.04 h (passes 1.25); R2 is approximately 1.45 against W9–12's
3.57 / 3.54 / 6.15 / 6.04 h (slightly above 1.44). Those rounded actuals imply
an R2 ceiling of about 6.95 h; recheck against final actual durations. R3 only
binds over 8 h; the existing 2,302 m plan target remains. R6 passes at 75 km.
Thresholds are unchanged; passing a distance check does not establish safety.

**Plan changes:** W13 running distance 78.62 → 75 km; P2 total 298.62 → 295 km.
W13 is P2's only distance-derived week, so this leaves every other week's
exact targets unchanged. Retain 7 h running / 2 h bike / 2 h gym / 11 h total
and the existing Long 2:45 entry. Make the session counts explicit in the week
summary: one strides session, two gym sessions and two 1 h rides; label uphill
treadmill work tentative. The existing long-run duration is not newly prescribed.

**Open:** treadmill effort, incline, duration and calf response. A harder
session is tentative, not an adopted workout; it would replace easy running
within the weekly volume, not be added on top. Uphill running still loads the
calf/Achilles and is not exempt from the volume/intensity tradeoff. Do not infer
permission for flat intervals or hill sprints from this tentative suggestion.

## Week of 2026-11-16 · plan wk 12 (P2)

**8 Nov evening amendment:** W11 is now aimed at 70 km / estimated 6.25 h,
all easy (see its amendment below). W12 remains 6.5 h / 70 km. Its projected
R1 is now 1.04; R2 approximately 1.35–1.36 if W10 finishes at 3.46–3.54 h.
These replace the earlier projections below, not the requirement to check actuals.

**Planning ahead, 8 Nov:** W11 has not started; its 60 km / estimated 5.25 h is
a plan, not an actual baseline. W10's final Sunday run is still outstanding.

**Dan's plan:** initially "7h of running", revised to "6.5h, something like 70k".
Adopt 6.5 h with an explicit 70 km aim, without a mandatory vert target as in
W11. Hours and easy effort take priority over distance; 70 km within 6.5 h
implies about 5:34/km, not a prescribed pace. Leave the existing 2.5 h bike,
2 h gym and weekend format unchanged pending the next review.

**Checks:**
- R1: 6.5 / 5.25 = 1.24, within 1.25. W11 would need at least 5.2 h for a
  6.5 h W12 to pass; do not add running in W11 just to earn that baseline.
- R2: approximately 1.43, within 1.44 but with little margin, using W8's
  5.85 h, W9's 3.57 h, projected W10 3.46–3.54 h and planned W11 5.25 h.
  R1/R2 together allow about 6.53–6.56 h under those assumptions. The earlier
  7 h suggestion would fail both checks. Recalculate from actual weeks before
  treating 6.5 h as appropriate; passing is not a guarantee against injury.
- R3 does not bind at 6.5 h; R6's 100 km cap exceeds the 70 km aim. R4 remains
  unchanged, and November is outside the Dec–Apr risk window.

**Plan changes:** W12 run_h 7.5 → 6.5; derived 84.2 → fixed 70 km; 2,466 m → no
vert quota. Total 12 → 11 h. P2 totals 353.4 km / 6,248 m → 339.16 km / 3,782 m,
preserving all other weekly targets at display precision rather than moving
W12's removed volume into them.

**Open:** confirm after W11's actual hours and recovery. The unchanged 3:00+2:15
weekend would concentrate 5.25 of 6.5 running hours into two days; it is not a
newly endorsed session prescription and needs reviewing before execution.

## Week of 2026-11-09 · plan wk 11 (P2)

**8 Nov evening amendment — current decision:** Dan: "Let's be more aggressive
next week and put 70k of running. My history supports this, I just skip any
intensity." Then clarified: "1x strides will be there." W11 60 → 70 km; estimated
running 5.25 → 6.25 h; total 9.25 → 10.25 h. Easy Z1/Z2 apart from one strides
session, no uphill tempo or hill sprints; retain one weekend long with duration
open, two gym sessions and 2×1 h easy cycling. The 6.25 h is
a planning estimate, not a required pace or proof of safety. No vert quota.

The history supports prior volume capacity: W1–6 actuals were 79.7 / 80.6 / 80.2 /
84.8 / 85.4 / 84.2 km, over 6.77–7.77 running hours, without recorded guardrail
flags. It does not establish that this post-off-season ramp is safe. If Sunday's
planned run takes 40–45 min, W10 ends at 3.46–3.54 h: W11 at 6.25 h gives R1
1.76–1.81 (fails 1.25) and R2 approximately 1.40 (passes 1.44). Without that run,
the latest recorded 2.79 h baseline gives R1 approximately 2.24 and R2 1.46,
both flags. Final checks require Sunday's actuals. Removing tempo and hill sprints does not
remove the volume flag; thresholds stay unchanged. R3 does not bind below 8 h,
R6 passes at 70 km, and no flat I/R is planned. Gym content and symptoms still
matter; two gym sessions are not an instruction to add two hard leg workouts.

P2 km total 339.16 → 349.16; vert unchanged at 3,782 m. Other weekly targets
are unchanged. The earlier decision and checks below are retained as history;
one strides session is retained explicitly. Long-run duration remains open.

**Close week (2026-11-02), checked 8 Nov before Sunday's run:** fresh incremental
Strava pull found 2 h 47 min 30 sec running / 32.20 km / 412 m climb, plus 58 min
22 sec gym. Longest run 90 min. Dan plans another ~8 km to finish around 40 km;
that run is not yet recorded, so the final weekly hours remain open.

**Dan's plan:** "60k mainly Z1/Z2, 1 strides + 1 weekend long; 2 gym sessions;
2 cycling training." No uphill tempo. Cycling remains the agreed 2×1 h easy
aerobic. Keep the existing 2 h gym budget across two sessions. Running is 60 km;
5.25 h is only a planning estimate (5:15/km), not a pace prescription or time cap.
No day-by-day schedule or fixed long-run duration has been chosen.

**Checks:**
- R1: if Sunday's run takes 40–45 min, W10 ends at 3.46–3.54 h. W11's estimated
  5.25 h gives 1.48–1.52×, above 1.25×; the passing ceiling would be 4 h 19–25 min.
  Dan chose 60 km after this warning; the threshold is not relaxed and the plan
  is not being described as medically safe.
- R2: approximately 1.17–1.18, below 1.44, using W7–9's exported 4.93 / 5.85 /
  3.57 h and W10's projected finish (the baseline is W7–10). Final checks require
  Sunday's actual duration and next week's actual running hours.
- R3 does not bind at the estimated 5.25 h; no vert quota is adopted. R6: 60 km
  is below 100 km. November is outside the Dec–Apr risk window.
- R4 remains unchanged: no flat I/R workout. Strides are not prescribed as an
  interval session; duration, repetitions and effort remain to be settled.

**Plan changes:** W11 7.0 → 5.25 estimated run h; derived 78.6 → fixed 60 km;
2,302 m → no vert target; back-to-back 2:30+2:00 → one weekend long. Bike and gym
remain 2 h each, in two sessions each; total 11 → 9.25 h. W11 explicitly skips
P2's uphill tempo and hill-sprint suggestions in favour of one strides session.
P2 totals 372 km / 8,550 m → 353.4 km / 6,248 m, removing W11's old allocation
without increasing the other weeks' targets at display precision.

**Open:** Sunday's actual run; long-run and strides details; gym-session duration
split and content. W12's unchanged 7.5 h would be 1.43× after a 5.25 h W11, so it
still needs review rather than automatic adoption.

## Week of 2026-11-02 · plan wk 10 (P2)

**Close week (2026-10-26):** 3.6 h running, 38.9 km, 653 m vert (183 m/h); no bike or
gym. Longest run 70 min. The first week after Slapy 47K (24 Oct).

**Dan's plan:** "Two weeks after Slapy are my off-season, I'm aiming for ~40k of
running with no extra cross-training." Then: "40 km, 4 hour target, no vert target, no
long." That covers wk 9 (26 Oct) and wk 10 (2 Nov).

**Checks** (R2 is now the week over the mean of the 4 weeks before, cap 1.44):
- Wk 9 fits it: 3.6 h, 38.9 km, no cross-training.
- Wk 10 at 4.0 h is WoW 1.12× over wk 9's 3.57 h and ACWR 0.76 over wk 6–9 (6.77,
  4.93, 5.85, 3.57 h): no flags.
- Wk 11's row (7.0 h running, "A · 2:30+2:00") would fail after a 4.0 h wk 10: R1 at
  1.75× (the cap allows 5.0 h) and R2 at 1.53 over wk 7–10 (4.93, 5.85, 3.57, 4.0 h;
  the cap allows 6.6 h). Both limits move with what wk 10 actually comes in at. Wk 12
  (7.5 h) and wk 13 (7.0 h) need checking against whatever wk 11 becomes.

**Plan changes:**
- `tl/plan.py` wk 9 and wk 10 (were 9 h / 5.5 run / 2.5 bike / 1.0 gym / "Long 2:00"
  and 11 h / 6.5 / 2.5 / 2.0 / "Long 2:30") → 4 h running only, 40 km, no vert target,
  "Off-season · no long run". The 40 km sits in `OWN_KM` and is kept out of P2's km/vert
  split.
- P2 published totals 427 km / 12,500 m → 372 km / 8,550 m, so wk 8 and wk 11–13 keep
  their km and vert targets (the off-season weeks carry 80 km and no vert).

**14 Nov phase correction:** Dan asked to separate Slapy from P2. W8 (19–25 Oct)
now has its own S · Slapy race block; P1 remains W1–7 and P2 becomes W9–13
(26 Oct–29 Nov). Move W8's existing allocation, 50.54 km / 1,480 m, out of P2:
349.16 km / 3,782 m → 298.62 km / 2,302 m. Weekly targets remain unchanged at
display precision; hours, guardrails and later phase dates are unchanged.

**Chianti goal (set 2026-11-02):** UTMB index ≥ 700, 720+ if the back half holds. Dan
first put it at 720–750 and Slapy 47K at ~780; the utmb.world data says otherwise. His
record there is 100K index 665 (Lavaredo 80K, 10:20:23), and Slapy 2026 is not yet
scored: fitting the 2025 Slapy finishers maps 3:59:57 to ~700–725. A log-time fit of
UTCC 2026 finishers whose only indexed 100M result is that race (n = 81, residual sd
3–4 pts), scaled 1.029× for the 2027 course (123 km / 5200 m), gives: 650 ≈ 14:20,
665 ≈ 14:00, 700 ≈ 13:20, 720 ≈ 12:57, 750 ≈ 12:25. The formula is private, so these
are estimates, ±10 min. 720–750 means 10–15 % faster than his Lavaredo-level decay
over 123 km, so it hangs on the back half: 4–5 h longs with 350–450 m/h, back-to-back
weekends, one 60–75 km rehearsal at 80–90 g/h, pre-dawn kit runs for the 04:00 start.
Workings in [this thread](https://ampcode.com/threads/T-01a19750-5309-73cb-bc24-fc9dd100d866).

**Open:**
- How Dan returns from the off-season in wk 11–13 (currently 7.0 / 7.5 / 7.0 h running
  with 2 h bike and 2 h gym), given the R1 and R2 checks above. Ramps suggested while
  working out how to encode the off-season are in [Claude Fable's](https://ampcode.com/threads/T-01a197fb-7ab3-77f6-9458-97685581d6b1)
  and [Gemini Argon's](https://ampcode.com/threads/T-01a197fb-86eb-71ce-b0fc-fe456016dc44)
  threads; neither is adopted.
