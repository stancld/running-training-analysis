# Training Logbook

[![Current focus: Chianti 120K by UTMB · 20 Mar 2027](https://img.shields.io/badge/current_focus-Chianti_120K_by_UTMB_%C2%B7_20_Mar_2027-2f5d63)](https://stancld.github.io/running-training-analysis/)

Dan's training logbook, and `tl`, the dependency-free Python package that builds
it from his local Strava/COROS cache. The current focus is the Chianti 120K by
UTMB (Ultra Trail Chianti Castles, 20 March 2027).

**Read it:** https://stancld.github.io/running-training-analysis/ (public by
link, `noindex`).

## The diary

A React app under `web/`, built from the JSON payload `tl` writes. The cache
supplies actuals, `tl/plan.py` supplies targets and the browser checks hypothetical weeks.

| section | what it shows |
|---|---|
| This week | running hours against the plan, km, climb, climb density, the weekend's planned long run, a link to the phase's quality sessions and next week's plan targets |
| Training guardrails | the five guardrails and six weeks of history. Partial weeks remain unscored. |
| Fitness & form | fitness (CTL), fatigue (ATL) and form (yesterday's CTL − ATL, as in the TrainingPeaks PMC) over the last 12 weeks |
| Week by week | recent runs, current progress, upcoming weekly targets and a what-if check of running hours, distance, climb and session format |
| The 29-week plan | planned against actual running hours for every week, its phases and race weeks; beyond 8 weeks, bands instead of numbers. The selected week also lists its phase's suggested quality sessions (`plan.QUALITY`, uphill-first sessions drawn from Kilian Jornet's posts and Uphill Athlete and adapted to Dan's record; each note says whose claim it is), with the reasoning and sources folded away |
| Heart-rate zones by phase | time per HR zone for each phase, opening into weekly columns; Running or Total (runs plus rides, with ride power zones) |
| Weekly diary | one entry per week since the plan started: sessions, notes, plan comparison and verdicts |
| Every month since 2023 | monthly running hours or climb density (m/h) as a trend line and a heatmap, with injury months, Dec–Apr risk months and yearly totals; each month opens into its stats, sport split and the same month in other years |
| Week ledger | the last 26 weeks with the same ok / watch / flag status, ratios and volumes |
| Chianti 120K goal | Dan's UTMB-index goal (`plan.GOAL`) on a scale of what each index means on the course: an estimated finish time, a place in the 2026 field and the Lavaredo 80K equivalent, with his current index, the goal, the stretch and the fade band marked |

## Running tl

The CSV cache in `data/` is personal and gitignored, so a fresh clone has no
data. Set up once with `uv sync`.

    uv run tl site [path]         write web/src/payload.json (or path)
    uv run pytest                 e2e: a temp cache through `tl site` (never touches data/)

## Working on the page

Local builds use the committed snapshot unless you regenerate it. With private
refresh enabled, the next refresh publishes UI changes with fresh data.

    cd web && bun install && bun run dev    # live preview; reloads when tl site rewrites the payload
    cd web && bun run build                 # type-check and build web/dist, as Pages does
    cd web && bun run lint                  # Biome lint + format check; `bun run format` fixes; husky runs it on commit
    cd web && bunx playwright test          # e2e on the built page

Weeks are named by plan week (W1–W29) and dates, with the ISO week as secondary
text. Slapy race week (W8, 19–25 October) has its own block, S, between P1's
build and P2's recovery; its HR-zone totals are kept out of both training blocks.
Dan's explicit weekly distance and climb targets live in `plan.OWN_TARGETS`;
reducing a week removes that volume from its phase rather than moving it into
later weeks. Weekly session choices override the phase's general suggestions.
The current calendar week is included even before its first activity.
On a phone each tab has its own URL hash (`#today`, `#plan`, `#diary`,
`#history`); every section also has an anchor (`#rails`, `#quality`, `#ledger`, …)
that the laptop's jump bar uses.

On **Plan**, select a written target and try full-week totals. R1 and R2 use
rounded hours from completed weeks, an editable finish estimate for the current
week and targets for intervening weeks. The double-long shortcut adds both
durations to logged time only when selected. R4 flags intervals and repetitions
below 20 m of climb per session km, including any already logged this week.
Enter the whole session's distance and climb within the weekly totals. Flat
threshold (T) has separate phase limits. Z3 or Z4 alone leaves R4 open.
Switching phone tabs keeps the draft in memory. Reset, changing weeks or
reloading discards it. It never edits the diary or the plan.

**Refresh via GitHub** opens the private data refresh workflow in a new tab.
Sign in with write access, choose **Run workflow** on `master` and leave all
correction fields blank. Reload the diary after deployment. GitHub handles
authorization; the public page has no dispatch credentials.

## Workflow after a session

1. Append to `data/activities.csv`, `labels.csv`, `re.csv`, `hr.csv` — never
   re-pull history. On a day with several runs, write one `labels.csv` /
   `re.csv` row per run in the same order as `activities.csv`; `hr.csv` rows are
   matched to runs by duration.
2. Session notes go in `data/notes.csv` (`date,name,note`).
3. `uv run python scripts/fetch_zones.py` appends zone seconds for new
   plan-period runs to `coros_zones.csv` (`zones.csv` before 14 Dec 2026)
   and rides (HR and power) to `ride_zones.csv`
   from their Strava streams (needs
   `STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET` and a refresh token with
   `activity:read_all`). Runs without a row fall back to their average HR.
4. Without private refresh, `uv run tl site` rebuilds the payload. Commit and push
   `web/src/payload.json` for the Pages workflow to publish it.
5. Once a week, review the close week with an agent in `LOG.md`: Dan plans the next
   one, the agent checks it against the guardrails, and his volume changes go into
   `tl/plan.py`.

From 14 Dec 2026 (W16), runs use Dan's six COROS bands: ≤139, 140–160,
161–174, 175–183, 184–188 and ≥189 bpm. The dashboard splits P3 at that
Monday. Earlier runs keep their five Strava bands because the cache contains
zone totals, not the original samples. The normal refresh fills missing COROS
rows within its overlap without changing `zones.csv`. Total still adds run and
ride minutes by zone number; only runs contribute to Z6.

### From an Amp orb

Without the optional private refresh setup below, GitHub Actions only builds the
committed payload. An Amp orb can run the same workflow on a copy of the cache:

1. Append the session to the CSVs locally (steps 1–2 above) and upload the whole
   cache into the orb's `data/`. A fresh orb has no CSVs.
2. `uv run python scripts/fetch_zones.py` reads `STRAVA_CLIENT_ID`,
   `STRAVA_CLIENT_SECRET` and `STRAVA_REFRESH_TOKEN` from the orb's environment,
   set as Amp secrets. If Strava rotates the token, the new one lands only in
   the orb's `~/.config/tl/strava_refresh_token`, so update the secret with it.
3. `uv run tl site`, `uv run pytest`, then commit and push
   only `web/src/payload.json`; the CSVs stay gitignored.
4. Download the updated `zones.csv`, `coros_zones.csv` and `ride_zones.csv` back to Dan's machine;
   the orb's copy is disposable, not a durable checkpoint.

### Free daily refresh (GitHub-only, requires private setup)

`Refresh training data` (`.github/workflows/refresh.yml`) supports a daily run at
06:23 UTC (07:23 Prague in winter, 08:23 in summer) and **Run workflow** on master.
It stays disabled until `TRAINING_REFRESH_ENABLED=true` is configured. Standard
Linux runners in this public repository are free; the state repository does not
run Actions or use billed artifacts. GitHub can delay scheduled runs;
inactive public repositories may have schedules disabled after 60 days.

The private `stancld/training-data-state` repository holds only
`cache.tar.gz.gpg` (CSV cache plus ID ledger) and `refresh-token.gpg`, encrypted
with GnuPG AES-256 and integrity protection. Raw CSVs and plaintext tokens are
**never committed**, even to the private repository. No AWS account, paid service,
Actions cache or raw-data workflow artifact is needed. Both private repositories
and standard public-repository Actions runners are included in GitHub Free.

Setup:

1. Create `stancld/training-data-state` as **private**, initialized with a README.
   Keep it private and do not add workflows. The script verifies its visibility
   and uses its default branch. GitHub keeps old encrypted checkpoints in Git
   history; budget for gradual repository growth and retain the encryption key
   in a password manager. Key rotation does not erase old ciphertext/history.
2. Create a fine-grained GitHub token restricted to **that state repository**,
   with Contents read/write (and required Metadata read). Store it as the
   `TRAINING_STATE_TOKEN` Actions secret on `running-training-analysis`.
   Its normal `GITHUB_TOKEN` cannot access another private repository. Set a
   suitable expiry and replace the token before it expires.
3. Generate a strong random single-line encryption key (at least 32 characters)
   in a password manager. Store it as `TRAINING_STATE_KEY`, alongside
   `STRAVA_CLIENT_ID` and `STRAVA_CLIENT_SECRET`, in GitHub's private Actions
   secret settings. Never enter these in chat, tracked files or command-line
   arguments. Existing Amp secrets are not automatically GitHub secrets.
   Restrict the **github-pages environment** to master; never run secret-bearing
   refresh code from untrusted branches or PRs.
4. On the machine holding the **authoritative raw cache**, privately configure
   `GH_TOKEN` and `TRAINING_STATE_KEY` using secure environment input. Put the
   current Strava refresh token in `~/.config/tl/strava_refresh_token` (mode 600),
   then run `uv run python scripts/fetch_zones.py --seed`. This encrypts and
   uploads the full seed plus token in one GitHub-signed commit; it refuses to
   overwrite an existing seed. The cache must be complete through its last
   activity day, including every session that day. Never reconstruct it from
   rounded `web/src/payload.json`. All curated CSVs are preserved.
5. Set the Actions variable `TRAINING_REFRESH_ENABLED=true` and run the workflow
   manually first (choose master).
   Missing seed/token or denied storage access fails closed: no history re-pull,
   fallback to an old token, or partial page deployment. Verify the private checkpoint
   and Pages result before relying on the schedule.

`uv run python scripts/fetch_zones.py --refresh` appends activities (distance,
moving minutes, climb, race sport marker), measured run HR, Strava activity titles
and plan-period zone streams. Titles appear on the public diary; descriptions from
activity details are never saved or published. The first run starts **after the seed's last complete day**.
Subsequent runs re-query a seven-day overlap by Strava ID; IDs and the scan watermark
live in private `data/strava_sync.json`. Uploaded activities dated today are included
too; future local dates are excluded. The ID ledger prevents duplicates when
another workout is uploaded later the same day. A refresh is a snapshot of what
is already uploaded, not a live workout feed.
Delayed uploads older than that overlap, deletions, other measurement changes,
COROS-only activities and historical omissions require a manual cache update.
Title and running ascent edits within the overlap are appended to private
`data/strava_titles.csv`, keyed by Strava ID. The first row identifies the cached
session by date, sport, distance, moving time and climb. The latest row supplies
the title and running ascent. Ambiguous matches stay
unnamed rather than labelling the wrong session. Nonempty manual names in
`notes.csv` take precedence; manual notes are preserved. No existing rows are
rewritten. Labels, feel, notes and relative effort remain manual; titles are
displayed as written, not interpreted as workout labels. New activities without RE
use the existing load fallback, rather than inventing effort or workout labels.

When a recorded run reports zero climb, the refresh checks Strava's activity
detail for a positive total, then sums lap gains only if every lap has one.
It caches only the date, ID and result in private `data/strava_laps.csv`.
Zero or missing results are retried within the seven-day overlap. Titles never
supply measurements.

If Strava omits treadmill climb, use the recorded COROS total. Run the refresh workflow
with `elevation_date`, the exact `elevation_name` and `elevation_metres` (the total
ascent, not an increment). Leave all three blank for a normal refresh. The local
equivalent is `uv run python scripts/fetch_zones.py --set-elevation DATE NAME METRES`
on a restored cache. This appends private `data/elevation.csv`, matched by date,
sport, exact distance and moving minutes; ambiguous sessions fail rather than
receiving the wrong ascent. The latest correction replaces the imported climb
for all totals and guardrails. Raw activity rows, names and other measurements
stay unchanged. Corrections survive checkpoints and future refreshes; repeating
the same correction does not add elevation twice. Never commit the correction CSV.

Every CI run uses `--restore` to download the archive and token from one exact
private-repository commit. It saves Strava's returned encrypted refresh token
**before** using the access token; only a successfully fetched
and rendered cache replaces the archive. A later build/deployment failure can
therefore retry without duplicating activities or losing a rotated token. There
is still an unavoidable failure window between Strava issuing a token and GitHub
acknowledging its write; recover via private OAuth reauthorization if that happens.
Writes use GitHub's `createCommitOnBranch` API (GitHub-signed commits, checked for
a valid signature), with `expectedHeadOid` compare-and-swap. A stale writer fails
instead of overwriting newer state. An ambiguous API failure is not retried
blindly: restore remote state first. No signing key is stored in the workflow.
Do not refresh the same Strava grant simultaneously from another orb/machine:
GitHub's concurrency lock cannot serialize external OAuth clients.

Refresh and existing manual Pages deployments share one non-cancelling lock.
GitHub may replace an older *pending* run with a newer pending run; it never runs
two holders concurrently. A refresh refuses to publish if master advanced while
it ran. It builds/deploys the generated page directly, **without committing the
payload** or requiring a bot signing key. With refresh enabled, Pages skips
snapshot deployments on push. **Run workflow** on Pages still publishes the
committed snapshot; a later refresh regenerates from the private checkpoint.
Only `web/dist` is published. Committed payload freshness is independent of the
daily deployed page.

Before manually extending the cache, disable refresh and wait for the active run
to finish. On a fresh disposable checkout, configure the private secrets and run
`uv run python scripts/fetch_zones.py --restore` (it refuses to overwrite raw
CSVs). Preserve its ID ledger while adding manual rows; render with `uv run tl site`,
then upload with `uv run python scripts/fetch_zones.py --save`. Do not manually
add Strava activities the next refresh will ingest, or upload a stale local cache
over the checkpoint. Re-enable only after uploading a complete archive. For a local
`--refresh`, retain the disposable copy only on full success; CI never persists
partially appended files. Keep raw CSVs, the ledger and tokens out of commits,
logs and public artifacts throughout.

## Guardrails encoded

Every threshold is a constant in `tl/config.py`, drawn from Dan's own injury
history.

| rule | limit | `tl/config.py` | why, from Dan's record |
|---|---|---|---|
| R1 | week-over-week running hours ≤ 1.25× | `WOW_CAP` | the single strongest injury predictor in the record |
| R2 | acute:chronic running hours (the week : mean of the 4 before it) ≤ 1.44 | `ACWR_CAP` | uncoupled, so the week does not dilute its own baseline; as strict as the old coupled 1 wk : 4 wk ≤ 1.30 |
| R3 | ≥ 300 m of climb per running hour on weeks over 8 h | `VERT_FLOOR`, `BIG_WEEK_H` | flat volume is the mechanism behind the calf and shin failures |
| R4 | no *flat* interval or repetition work | `BANNED_TYPES` | uphill reps carry the intent of the rule and are not flagged |
| R6 | ≤ 100 km of running per week | `KM_CEILING` | |
| Dec–Apr | big weeks in these months are called out | `RISK_MONTHS` | six of nine overuse onsets fall in that window |
