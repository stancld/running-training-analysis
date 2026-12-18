import { useEffect, useState } from 'react';
import { DATA, type DiaryWeek, type PlanWeek } from './data';
import {
  MARK,
  addDays,
  curIdx,
  day,
  hm,
  lastRace,
  n,
  phaseShort,
  phaseSpans,
  planWeek,
  span,
  useRenderedWidth,
  useWide,
  weekTitle,
  type Status,
} from './format';

const P = DATA.plan,
  PROV = DATA.provisional;
const actual = Object.fromEntries(DATA.weeks.map(w => [w.start, w]));
const G = DATA.guardrails;
const targets = curIdx < 0 ? [] : P.slice(curIdx).filter(p => p.committed);
const now = targets[0];
const logged = actual[now?.start];
const loggedKm = clean(logged?.km ?? 0);
const displayKm = loggedKm > G.km ? loggedKm : +loggedKm.toFixed(1);
const recent = DATA.diary.filter(w => w.start <= now?.start).slice(-4);
const zoneWeeks = DATA.zones.phases.flatMap(p => p.weeks);
const coros = (start: string) => DATA.zones.coros_start && start >= DATA.zones.coros_start;

function runContext(w: DiaryWeek) {
  const z = zoneWeeks.find(x => x.start === w.start)?.run;
  const pair = w.back_to_back;
  if (!w.run_h) return 'No running logged';
  return [
    pair ? `Double ${hm(pair[0] / 60)} + ${hm(pair[1] / 60)}` : `Longest ${hm(w.longest / 60)}`,
    z && z.stream + z.measured + z.modelled
      ? `${coros(w.start) ? 'COROS' : 'Strava'} Z3 ${z.minutes[2]}′ · Z4 ${z.minutes[3]}′`
      : 'No HR data',
    ...w.flags.map(f => (f.code === '--' ? 'Dec–Apr' : `${f.code} flag`)),
  ].join(' · ');
}

function WeekNumbers({
  km,
  run_h,
  vert,
  density,
}: {
  km: number;
  run_h: number;
  vert: number | null;
  density?: number;
}) {
  return (
    <>
      <b>{km}</b>
      <span>{run_h}</span>
      <span>{vert === null ? '—' : n(vert)}</span>
      <span>{vert === null || !run_h ? '—' : (density ?? Math.round(vert / run_h))}</span>
    </>
  );
}

export function WeekPlanner() {
  const [selected, select] = useState(targets[1] ?? now);
  const [more, setMore] = useState(false);
  const wide = useWide();
  if (!selected)
    return (
      <div id="plan">
        <a className="plan-link" href="#macrocycle">
          View the full plan →
        </a>
      </div>
    );
  const gap = (v: number, unit: string) => `${n(Math.abs(v))} ${unit}${v < 0 ? ' over' : ''}`;
  const progress = now.km ? Math.round((logged.km / now.km) * 100) : null;
  return (
    <section id="plan" className="planner" aria-labelledby="planner-h">
      <div className="card overview">
        <header className="distance">
          <svg viewBox="0 0 320 160" aria-hidden="true">
            {Array.from({ length: 26 }, (_, i) => (
              <path
                key={i}
                transform={`translate(274 48) scale(${0.18 + i * 0.105}) rotate(${i * 1.1})`}
                d="M-87 -33C-72 -66 -37 -45 -23 -57S22 -99 45 -69S61 -13 84 3S89 44 51 49S29 81 -1 79S-24 47 -52 42S-64 22 -79 13S-94 -14 -87 -33Z"
                vectorEffect="non-scaling-stroke"
              />
            ))}
          </svg>
          <div className="ch">
            <h2 id="planner-h">Week by week</h2>
            <span className="push">{day(DATA.today, true)}</span>
          </div>
          <div className="distance-stat">
            <strong>{displayKm}</strong> / {now.km} km <span className="push">W{now.index} · so far</span>
          </div>
          {progress !== null && (
            <div className="distance-track">
              <i style={{ width: `${Math.min(progress, 100)}%` }} />
            </div>
          )}
          <p>
            Gap to target · {gap(now.km - displayKm, 'km')} · {gap(now.run_h - logged.run_h, 'h')}
            {now.vert !== null && ` · ${gap(now.vert - logged.vert, 'm')}`}
          </p>
        </header>
        {DATA.cache.stale > 0 && <p className="caption">Last activity: {day(DATA.cache.last, true)}</p>}
        <div className="compare heading">
          <span>Running</span>
          <span>km</span>
          <span>Hours</span>
          <span>Climb m</span>
          <span>m/h</span>
        </div>
        {recent.map(w => (
          <div key={w.start} className={`compare logged${w.current ? ' now-row' : ''}`}>
            <strong>
              {planWeek(w.start) ?? 'Lead-in'} · {day(w.start)}
            </strong>
            <WeekNumbers km={w.current ? displayKm : w.run_km} run_h={w.run_h} vert={w.run_vert} density={w.density} />
            <small>
              <b>{w.current ? 'So far' : 'Actual'}</b> {runContext(w)}
            </small>
          </div>
        ))}
        <p className="eyebrow pick">Pick a target to try a change</p>
        {targets.slice(0, more ? targets.length : 4).map(p => (
          <button
            type="button"
            key={p.start}
            className="compare target"
            aria-pressed={selected === p}
            aria-controls="scenario"
            onClick={() => {
              select(p);
              const panel = document.getElementById('scenario');
              if (!panel) return;
              const top = panel.getBoundingClientRect().top;
              const fields = panel.querySelector('.volumes');
              if (
                !wide ||
                top < parseFloat(getComputedStyle(panel).scrollMarginTop) ||
                (fields && fields.getBoundingClientRect().bottom > innerHeight)
              ) {
                panel.focus({ preventScroll: true });
                panel.scrollIntoView();
              }
            }}
          >
            <strong>
              W{p.index} · {day(p.start)}
            </strong>
            <WeekNumbers {...p} />
            <small>
              <b>Target</b> {p.race ?? p.weekend} <span aria-hidden="true">↗</span>
            </small>
          </button>
        ))}
        {targets.length > 4 && (
          <button type="button" className="more-weeks" aria-expanded={more} onClick={() => setMore(!more)}>
            {more ? 'Show fewer targets −' : `All ${targets.length} weekly targets +`}
          </button>
        )}
        <p className="caption">
          Target hours are estimates. Z3 and Z4 minutes use each week’s bands and aren’t directly comparable across
          systems.
        </p>
      </div>
      <div className="card" id="scenario" tabIndex={-1}>
        <Scenario key={selected.start} week={selected} />
      </div>
    </section>
  );
}

type Check = [string, Status, string];

// Drop binary arithmetic noise before testing a cap or flooring whole minutes/metres.
function clean(value: number) {
  return Number(value.toPrecision(14));
}

// Like Week.flags in tl/periods.py, short weeks are exempt even when the raw ratio is high.
function loadCheck(code: string, h: number, base: number | undefined, limit: number): Check {
  if (base === undefined) return [code, 'open', 'No prior weeks'];
  if (!base) {
    if (code === 'R1') return [code, 'open', 'No running last week · ratio undefined'];
    return [code, h > 3 ? 'flag' : 'ok', 'No prior running · flags above 3 h'];
  }
  const cap = Math.max(3, clean(base * limit));
  const over = h > cap;
  const minutes = Math.round((h - cap) * 60);
  const margin = over ? `${minutes || '<1'} min over · ` : '';
  // A rounded-up minute would put someone following the displayed limit over it.
  const rule = h <= 3 ? 'exempt at ≤3 h' : `${margin}limit ${hm(Math.floor(clean(cap * 60)) / 60)}`;
  return [code, over ? 'flag' : 'ok', `${(h / base).toFixed(2)}× vs ${limit}× · ${rule}`];
}

const completed = DATA.weeks.filter(w => w.start < now?.start).slice(-4);

function loadChecks(h: number, hours: number[]) {
  const mean = hours.length ? hours.reduce((a, b) => a + b, 0) / hours.length : undefined;
  const checks = [loadCheck('R1', h, hours.at(-1), G.wow), loadCheck('R2', h, mean, G.acwr)];
  return { mean, checks };
}

function climbCheck(h: number, climb: number | null): Check {
  const floor = clean(G.vert_floor * h);
  const big = h > G.big_week_h;
  const rule = big ? `minimum ${n(floor)} m` : `${G.vert_floor} m/h required only over ${G.big_week_h} h`;
  if (climb === null) return ['R3', 'open', `Unknown climb · ${rule}`];
  const short = climb < floor;
  const deficit = short && big ? ` · ${margin(floor - climb)} m short` : '';
  return ['R3', short ? (big ? 'flag' : 'watch') : 'ok', `${Math.floor(clean(climb / h))} m/h · ${rule}${deficit}`];
}

function margin(delta: number) {
  return delta < 0.001 ? '<0.001' : n(delta);
}

// Only the explicit h:mm+h:mm template gives two durations. An open weekend has no implied load.
function doubleFinish() {
  const pair = now.weekend.match(/^[AC] · (\d+):(\d\d)\+(\d+):(\d\d)$/);
  if (!pair) return null;
  const [, h1, m1, h2, m2] = pair.map(Number);
  return +(logged.run_h + h1 + h2 + (m1 + m2) / 60).toFixed(2);
}

const formats = ['Flat steady', 'Flat T', 'Intervals / reps'] as const;
type Format = (typeof formats)[number] | 'open';
const uphill = G.uphill_m_per_km ?? 20;
const firstFlatT = P.filter(p => p.phase === 'P3')[4];

function sessionCheck(
  draft: { format: Format; sessionKm: string; sessionM: string },
  availableKm: number,
  availableM: number | null,
  alreadyFlat: boolean,
): Check {
  if (alreadyFlat) return ['R4', 'flag', 'Flat intervals or reps already logged this week.'];
  if (draft.format === 'open') return ['R4', 'open', 'Zone alone can’t identify flat intervals or reps.'];
  if (draft.format === 'Flat steady')
    return ['R4', 'watch', 'Continuous work is outside R4. Watch calf and shin load.'];
  if (draft.format === 'Flat T')
    return ['R4', 'watch', 'Threshold (T) is outside the I/R ban, even in sets. Check phase limits.'];
  const km = Number(draft.sessionKm),
    m = Number(draft.sessionM);
  if (km <= 0 || !draft.sessionM || m < 0)
    return ['R4', 'open', `Enter session distance and climb. Below ${uphill} m/km counts as flat.`];
  if (km > availableKm || (availableM !== null && m > availableM))
    return ['R4', 'open', 'Session exceeds the distance or climb left in this projection.'];
  const flat = m < clean(km * uphill);
  return [
    'R4',
    flat ? 'flag' : 'ok',
    `${flat ? 'Flat' : 'Uphill'} I/R · ${m} m over ${km} km ${flat ? '<' : '≥'} ${uphill} m/km.`,
  ];
}

function Scenario({ week }: { week: PlanWeek }) {
  const isNow = week === now;
  const usesFinish = !isNow && week.index - now.index <= 4;
  const both = isNow || week === targets[1] ? doubleFinish() : null;
  const initial = {
    km: String(Math.max(week.km, isNow ? loggedKm : 0)),
    hours: String(Math.max(week.run_h, isNow ? logged.run_h : 0)),
    climb: week.vert === null ? '' : String(Math.max(week.vert, isNow ? logged.vert : 0)),
    finish: String(Math.max(now.run_h, logged.run_h)),
    format: 'open' as Format,
    sessionKm: '',
    sessionM: '',
    zone: '',
  };
  const [draft, set] = useState(initial);
  const km = Number(draft.km),
    h = Number(draft.hours),
    finish = Number(draft.finish);
  const climb = draft.climb === '' ? null : Number(draft.climb);
  const bands = coros(week.start) ? DATA.zones.bands : (DATA.zones.strava_bands ?? DATA.zones.bands);
  const field = (key: 'km' | 'hours' | 'climb' | 'finish' | 'sessionKm' | 'sessionM', label: string) => (
    <label>
      {label}
      <input
        type="number"
        min="0"
        step="any"
        inputMode="decimal"
        value={draft[key]}
        placeholder="Unknown"
        onChange={e => set({ ...draft, [key]: e.target.value })}
      />
    </label>
  );
  const invalid =
    !draft.km ||
    !draft.hours ||
    km < 0 ||
    h <= 0 ||
    (climb !== null && climb < 0) ||
    (usesFinish && (!draft.finish || finish < 0));
  const below =
    (usesFinish && finish < logged.run_h) ||
    (isNow && (h < logged.run_h || km < loggedKm || (climb !== null && climb < logged.vert)));
  // Never use a partly logged week as a completed baseline, even on a Sunday morning.
  const prior = [...completed, ...targets.filter(p => p.start < week.start)].slice(-4);
  const hours = prior.map(w => (w === now ? finish : w.run_h));
  const { mean, checks: load } = loadChecks(h, hours);
  const finishFlags = usesFinish
    ? loadChecks(
        finish,
        completed.map(w => w.run_h),
      ).checks.filter(([, status]) => status === 'flag')
    : [];
  const month = +week.start.slice(5, 7);
  const checks: Check[] = [
    ...load,
    climbCheck(h, climb),
    sessionCheck(
      draft,
      clean(km - (isNow ? loggedKm : 0)),
      climb === null ? null : clean(climb - (isNow ? logged.vert : 0)),
      isNow && !!recent.at(-1)?.flat_hard?.length,
    ),
    ['R6', km > G.km ? 'flag' : 'ok', `${km} of ${G.km} km${km > G.km ? ` · ${margin(km - G.km)} km over` : ''}`],
  ];
  return (
    <>
      <div className="ch">
        <h2>What if · W{week.index}</h2>
        <button className="more-weeks push" type="button" onClick={() => set(initial)}>
          Reset
        </button>
      </div>
      <p className="meta">
        {span(week.start, addDays(week.start, 6), true)} · {week.phase} {phaseShort(week.phase_name)}
      </p>
      <p className="reference">
        <b>Target</b> {week.km} km · {week.run_h} h · {week.vert === null ? 'no climb target' : `${n(week.vert)} m`} ·{' '}
        {week.race ?? week.weekend}
      </p>
      <p className="intro">Full-week totals · no changes to the plan</p>
      {isNow && (
        <p className="caption">
          So far: {loggedKm} km · {logged.run_h} h · {n(logged.vert)} m
        </p>
      )}
      <div className="volumes">
        {field('km', 'Run km')}
        {field('hours', 'Run hours')}
        {field('climb', 'Climb m')}
      </div>
      <fieldset className="effort" aria-label="Effort">
        {bands.slice(2, 4).map(b => (
          <button
            key={b.code}
            type="button"
            aria-pressed={draft.zone === b.code}
            onClick={() => set({ ...draft, zone: draft.zone === b.code ? '' : b.code })}
          >
            <b>{b.code}</b> {b.lo + 1}–{b.hi} bpm
          </button>
        ))}
      </fieldset>
      <fieldset className="effort" aria-label="Session format">
        {formats.map(format => (
          <button
            key={format}
            type="button"
            aria-pressed={draft.format === format}
            onClick={() => set({ ...draft, format: draft.format === format ? 'open' : format })}
          >
            {format}
          </button>
        ))}
      </fieldset>
      {draft.format === 'Intervals / reps' && (
        <div className="volumes session-climb">
          {field('sessionKm', 'Session km')}
          {field('sessionM', 'Session climb m')}
        </div>
      )}
      {week.phase === 'P3' && draft.format === 'Flat T' && (
        <p className="problem">
          P3: no flat T before W{firstFlatT.index}. Skip it during an R1/R2 breach and the week after. Limit T to 20 min
          in place of hills, at most every other week.
        </p>
      )}
      {week.phase === 'P3' && draft.format === 'Intervals / reps' && (
        <p className="problem">P3 excludes I/R even when the climb meets R4.</p>
      )}
      {usesFinish && (
        <div className="assumption">
          {field('finish', `W${now.index} finish h`)}
          <p>
            Assumed full week · {logged.run_h} h so far
            <br />
            Target {now.run_h} h · {now.weekend}
          </p>
        </div>
      )}
      {both !== null && (
        <button
          className="double"
          type="button"
          onClick={() => set({ ...draft, [isNow ? 'hours' : 'finish']: String(both) })}
        >
          If both longs are still ahead:{' '}
          <b>
            try W{now.index} at {both} h
          </b>
        </button>
      )}
      <div className="projection" aria-live="polite">
        {!invalid &&
          !below &&
          finishFlags.map(([code, , text]) => (
            <p className="finish-flag" key={code}>
              W{now.index} at {finish} h would flag {code}: {text}
            </p>
          ))}
        <p className="eyebrow">W{week.index} · Projected guardrails</p>
        {invalid || below ? (
          <p className="problem">
            {invalid
              ? 'Enter positive run hours and non-negative totals. Leave unknown climb blank.'
              : 'Full-week totals can’t be lower than the running already logged.'}
          </p>
        ) : (
          <>
            <ul>
              {checks.map(([code, status, text]) => (
                <li key={code} className={status}>
                  <i className={`mark sm ${status}`} role="img" aria-label={status}>
                    {MARK[status]}
                  </i>
                  <b>{code}</b>
                  <span>
                    {status === 'watch' && 'Watch · '}
                    {text}
                  </span>
                </li>
              ))}
            </ul>
            {mean !== undefined && (
              <p className="caption">
                R1 uses the last week. R2 uses the prior {hours.length}-week mean ({n(mean)} h):{' '}
                {prior
                  .map(
                    (w, i) =>
                      `${planWeek(w.start) ?? day(w.start)} ${hours[i]} h ${w === now ? 'assumed' : 'committed' in w ? 'target' : 'actual'}`,
                  )
                  .join(' · ')}
                . Ratios use rounded hours.
              </p>
            )}
            {h > G.big_week_h && (month === 12 || month <= 4) && (
              <p className="problem">Big week in the Dec–Apr injury window.</p>
            )}
            <p className="recovery">
              {draft.zone || 'Intensity'} can add load at the same {km} km. After a double long, check recovery and calf
              symptoms separately. Weekly ratios can’t measure readiness.
            </p>
          </>
        )}
      </div>
    </>
  );
}

function detail(i: number) {
  const p = P[i],
    a = actual[p.start];
  const head = `${weekTitle(p.start)} · ${p.phase} ${phaseShort(p.phase_name)}`;
  if (p.committed) {
    return [
      head,
      `Plan ${p.run_h.toFixed(1)} h run${p.bike_h ? ` · ${p.bike_h.toFixed(1)} h bike` : ''}${p.gym_h ? ` · ${p.gym_h} h gym` : ''} · ${p.km} km · ${p.vert === null ? 'no vert target' : `${n(p.vert)} m`}`,
      a ? `Ran ${a.run_h.toFixed(1)} h · ${+a.km.toFixed(1)} km · ${n(a.vert)} m · ${a.density} m/h` : 'Not run yet',
      p.race ?? `Weekend: ${p.weekend}`,
    ];
  }
  const q = PROV.find(x => x.phase === p.phase);
  return [
    head,
    'Provisional: the phase carries a band, not a weekly number',
    q
      ? `Run ${q.run_h[0].toFixed(1)}–${q.run_h[1].toFixed(1)} h/wk · bike ${q.bike_h[0].toFixed(1)}–${q.bike_h[1].toFixed(1)} h/wk`
      : '',
    q
      ? `${q.km[0]}–${q.km[1]} km · ${n(q.vert[0])}–${n(q.vert[1])} m · phase ${n(q.total_km)} km over ${q.weeks} wk`
      : '',
    p.race ?? '',
  ].filter(Boolean);
}

/* Suggested sessions for the selected week's phase; the reasoning stays folded away. */
function PhaseQuality({ phase }: { phase: string }) {
  const q = DATA.quality[phase];
  if (!q) return null;
  return (
    <div className="wq" id="quality">
      <p className="eyebrow">Quality this phase</p>
      <ul>
        {q.sessions.map(s => (
          <li key={s.name}>
            <b>{s.name}</b> {s.detail}
          </li>
        ))}
      </ul>
      <details>
        <summary>Why &amp; sources</summary>
        <ul>
          {q.notes.map(t => (
            <li key={t}>{t}</li>
          ))}
        </ul>
        <p>
          {q.sources.map((s, i) => (
            <span key={s.url}>
              {i ? ' · ' : ''}
              <a href={s.url} target="_blank" rel="noreferrer">
                {s.label}
              </a>
            </span>
          ))}
        </p>
      </details>
    </div>
  );
}

export function PlanChart() {
  const [sel, setSel] = useState(Math.max(0, curIdx));
  // This week's Quality link shows this week's phase, whatever week was picked before.
  useEffect(() => {
    const on = () => location.hash === '#quality' && setSel(Math.max(0, curIdx));
    addEventListener('hashchange', on);
    return () => removeEventListener('hashchange', on);
  }, []);
  // Below laptop width the canvas gets larger type and stretches with the column, so a
  // phone fits the whole macrocycle and a tablet does not blow the labels up.
  const wide = useWide(),
    f = wide ? 1 : 1.55;
  const [ref, px] = useRenderedWidth<HTMLDivElement>(334);
  const W = wide ? 1140 : Math.max(620, Math.round(px / 0.54)),
    H = wide ? 380 : 420,
    m = { t: 30 * f, r: 10, b: 84 * f, l: wide ? 56 : 54 };
  const iw = W - m.l - m.r,
    ih = H - m.t - m.b;
  const top = Math.max(...P.map(p => p.run_h), ...PROV.map(q => q.run_h[1]), ...DATA.weeks.map(w => w.run_h));
  const MAXH = Math.ceil(top / 2) * 2,
    slot = iw / P.length;
  const x = (i: number) => m.l + (i + 0.5) * slot;
  const y = (v: number) => m.t + ih - (v / MAXH) * ih;
  const bw = Math.min(26, slot - (wide ? 10 : 4));
  const idx = Object.fromEntries(P.map((p, i) => [p.start, i]));
  const grid = Array.from({ length: MAXH / 2 + 1 }, (_, k) => k * 2);
  const firstProv = P.findIndex(p => !p.committed);

  const by = m.t + ih + 30 * f;
  const every = wide || (slot * px) / W >= 22;

  const ran = P.filter(p => actual[p.start] && !actual[p.start].current);
  const hit = ran.length ? ran.reduce((s, p) => s + actual[p.start].run_h / p.run_h, 0) / ran.length : 0;
  const hz = DATA.horizon;

  return (
    <section className="card plan" id="macrocycle" aria-labelledby="plan-h">
      <div className="ch">
        <h2 id="plan-h">The {P.length}-week plan</h2>
        <p className="intro">
          Planned against actual running hours. Weeks are written only {hz.weeks} weeks ahead; later phases carry a
          band.
        </p>
      </div>
      <div className="chart" ref={ref}>
        {/* biome-ignore lint/a11y/useSemanticElements: SVG has no <fieldset>; the group exposes the week buttons. */}
        <svg
          viewBox={`0 0 ${W} ${H}`}
          role="group"
          aria-label="Planned versus actual weekly running hours across the macrocycle"
        >
          {grid.map(g => (
            <g key={g}>
              <line x1={m.l} x2={W - m.r} y1={y(g)} y2={y(g)} stroke="var(--line)" />
              <text x={m.l - 9} y={y(g) + 4} textAnchor="end" fontSize={12.5 * f} fill="var(--muted)">
                {g}h
              </text>
            </g>
          ))}
          {wide && (
            <text
              transform={`translate(14 ${m.t + ih / 2}) rotate(-90)`}
              textAnchor="middle"
              fontSize={12.5 * f}
              fill="var(--ink-2)"
            >
              Run hours
            </text>
          )}

          {PROV.map(q => {
            const a = idx[q.start];
            const last = P.reduce((acc, p, i) => (p.phase === q.phase ? i : acc), a);
            const x0 = x(a) - slot / 2 + 3,
              x1 = x(last) + slot / 2 - 3;
            const [lo, hi] = q.run_h,
              mid = (lo + hi) / 2;
            return (
              <g key={q.phase}>
                <rect
                  x={x0}
                  y={y(hi)}
                  width={x1 - x0}
                  height={y(lo) - y(hi)}
                  rx="3"
                  fill="var(--sunk-2)"
                  stroke="var(--line-2)"
                  strokeDasharray="3 3"
                />
                <line
                  x1={x0}
                  x2={x1}
                  y1={y(mid)}
                  y2={y(mid)}
                  stroke="var(--line-2)"
                  strokeWidth="1.5"
                  strokeDasharray="5 4"
                />
                {x1 - x0 > 70 * f && (
                  <text x={(x0 + x1) / 2} y={y(hi) - 7} textAnchor="middle" fontSize={11.5 * f} fill="var(--muted)">
                    {lo.toFixed(1)}–{hi.toFixed(1)} h
                  </text>
                )}
              </g>
            );
          })}

          {firstProv > 0 && (
            <g>
              <line
                x1={x(firstProv) - slot / 2}
                x2={x(firstProv) - slot / 2}
                y1={m.t - 12}
                y2={m.t + ih}
                stroke="var(--ink-2)"
                strokeDasharray="4 3"
              />
              {wide && (
                <text x={x(firstProv) - slot / 2 - 6} y={m.t + 8} textAnchor="end" fontSize={11.5} fill="var(--ink-2)">
                  written to here
                </text>
              )}
            </g>
          )}

          {P.map((p, i) => {
            if (!p.committed) return null;
            const a = actual[p.start],
              v = a ? Math.min(a.run_h, MAXH) : 0;
            return (
              <g key={p.start}>
                <rect
                  x={x(i) - bw / 2}
                  y={y(p.run_h)}
                  width={bw}
                  height={ih * (p.run_h / MAXH)}
                  rx="3"
                  fill={p.race ? 'var(--garnet-wash)' : 'var(--ghost)'}
                />
                {a && (
                  <rect
                    x={x(i) - bw / 2 + 3}
                    y={y(v)}
                    width={bw - 6}
                    height={ih * (v / MAXH)}
                    rx="2.5"
                    fill={p.race ? 'var(--garnet)' : 'var(--teal)'}
                  />
                )}
              </g>
            );
          })}

          {P.map((p, i) => {
            if (!p.race) return null;
            const band = PROV.find(q => q.phase === p.phase);
            const tip = p.committed ? Math.max(p.run_h, actual[p.start]?.run_h ?? 0) : band ? band.run_h[1] : p.run_h;
            const end = i > P.length / 2;
            return (
              <g key={p.start}>
                <line x1={x(i)} x2={x(i)} y1={m.t - 12} y2={y(tip) - 4} stroke="var(--garnet)" strokeWidth="1.5" />
                <circle cx={x(i)} cy={m.t - 12} r="3.5" fill="var(--garnet)" />
                <text
                  x={x(i) + (end ? -8 : 8)}
                  y={m.t - 8}
                  textAnchor={end ? 'end' : 'start'}
                  fontSize={11.5 * f}
                  fontWeight="600"
                  fill="var(--garnet)"
                >
                  {wide ? p.race : p.race.split(' ')[0]}
                </text>
              </g>
            );
          })}

          {sel >= 0 && <rect x={x(sel) - slot / 2} y={m.t} width={slot} height={ih} fill="var(--teal)" opacity=".13" />}
          {P.map((p, i) => (
            <g key={p.start}>
              <text
                x={x(i)}
                y={m.t + ih + 18 * f}
                textAnchor="middle"
                fontSize={12.5 * f}
                fontWeight={i === curIdx ? 700 : 400}
                fill={`var(${i === curIdx ? '--ink' : '--muted'})`}
              >
                {every || i === curIdx || (i % 2 === 0 && Math.abs(i - curIdx) > 1) ? p.index : ''}
              </text>
              {/* biome-ignore lint/a11y/useSemanticElements: SVG has no <button>; focus selects the week. */}
              <rect
                x={x(i) - slot / 2}
                y={m.t}
                width={slot}
                height={ih + 24}
                fill="transparent"
                className="hit"
                role="button"
                tabIndex={0}
                aria-label={`W${p.index}, ${day(p.start)}${p.race ? `, ${p.race}` : ''}`}
                onPointerEnter={e => e.pointerType === 'mouse' && setSel(i)}
                onFocus={() => setSel(i)}
                onClick={() => setSel(i)}
              />
            </g>
          ))}

          {phaseSpans.map(b => {
            const x0 = x(b.a) - slot / 2 + 1,
              x1 = x(b.b) + slot / 2 - 1;
            const now = curIdx >= b.a && curIdx <= b.b;
            const name = phaseShort(b.name),
              fit = (name.length * 7.2 + 30) * f < x1 - x0;
            return (
              <g key={b.phase}>
                <rect
                  x={x0}
                  y={by}
                  width={x1 - x0}
                  height={44 * f}
                  rx="3"
                  fill={`var(${now ? '--teal-wash' : '--sunk'})`}
                  stroke={`var(${now ? '--teal-2' : '--line'})`}
                />
                <text x={(x0 + x1) / 2} y={by + 18 * f} textAnchor="middle" fontSize={12 * f} fill="var(--ink)">
                  <tspan fontWeight="600">{b.phase}</tspan>
                  {fit ? ` ${name}` : ''}
                </text>
                {(b.b - b.a + 1) * slot > 70 * f && (
                  <text x={(x0 + x1) / 2} y={by + 35 * f} textAnchor="middle" fontSize={11.5 * f} fill="var(--muted)">
                    wk {P[b.a].index}–{P[b.b].index}
                  </text>
                )}
              </g>
            );
          })}
        </svg>
      </div>
      <div className="week-detail" aria-live="polite">
        {/* The chart's week columns are ~11 px wide on a phone; these step through weeks. */}
        <div className="wd-head">
          <button type="button" aria-label="Previous week" disabled={sel === 0} onClick={() => setSel(sel - 1)}>
            ‹
          </button>
          <b>{detail(sel)[0]}</b>
          <button type="button" aria-label="Next week" disabled={sel === P.length - 1} onClick={() => setSel(sel + 1)}>
            ›
          </button>
        </div>
        {detail(sel)
          .slice(1)
          .map(l => (
            <span key={l}>{l}</span>
          ))}
        <PhaseQuality phase={P[sel].phase} />
      </div>
      <div className="legend">
        <span>
          <i className="swatch" style={{ background: 'var(--teal)' }} />
          Actual
        </span>
        <span>
          <i className="swatch" style={{ background: 'var(--ghost)' }} />
          Weekly target
        </span>
        <span>
          <i className="swatch" style={{ background: 'var(--garnet)' }} />
          Race week
        </span>
        <span>
          <i className="swatch band" />
          Phase band (not yet written)
        </span>
        {lastRace && (
          <span className="push">
            Last race: <strong>{lastRace.name}</strong> · {day(lastRace.date, true)}
          </span>
        )}
      </div>
      <p className="caption">
        Written week by week through {day(hz.date, true)}: {hz.committed} of {P.length} weeks.{' '}
        {ran.length
          ? `${ran.length} completed so far, averaging ${(hit * 100).toFixed(0)}% of planned running hours.`
          : 'Actuals appear here as weeks are completed.'}
      </p>
    </section>
  );
}

const ord = (p: number) => {
  const teens = p % 100 >= 11 && p % 100 <= 13;
  return `${p}${['th', 'st', 'nd', 'rd'][teens ? 0 : p % 10] ?? 'th'}`;
};

/* The UTMB-index goal against what each index means on the course. On a wide screen the
   ladder is a scale, so the fade band reads as the short distance it is; on a phone the
   same rungs are a table, since the labels would collide on a 650–665 gap. */
export function Goal() {
  const R = DATA.race,
    g = R.goal,
    wide = useWide();
  const lo = g.ladder[0].index,
    hi = g.ladder[g.ladder.length - 1].index;
  const x = (i: number) => `${((i - lo) / (hi - lo)) * 100}%`;
  const kind = (i: number) => (i === g.now ? 'now' : i === g.goal ? 'goal' : i === g.stretch ? 'stretch' : '');
  const tag = { now: 'Now · 100K index', goal: 'Goal', stretch: `${g.stretch}+ if the back half holds` };
  return (
    <section className="card goal" id="goal" aria-labelledby="goal-h">
      <div className="ch">
        <h2 id="goal-h">{R.name} goal</h2>
        <span className="eyebrow">UTMB index → finish time</span>
        <span className="meta push">
          {R.course} · {day(R.date, true)} · places in the {n(g.field)}-strong 2026 field
        </span>
      </div>
      {wide ? (
        <div className="ladder">
          <i className="fade" style={{ left: x(g.fade[0]), width: `calc(${x(g.fade[1])} - ${x(g.fade[0])})` }}>
            <small>fade band</small>
          </i>
          {g.ladder.map(r => {
            const k = kind(r.index);
            return (
              <div key={r.index} className={`rung ${k}`} style={{ left: x(r.index) }}>
                {(k === 'now' || k === 'goal') && <small className="rung-note">{tag[k]}</small>}
                <b>{r.index}</b>
                <button type="button" aria-label={`Index ${r.index}: ${r.time}, about ${ord(r.place)}`}>
                  <span className="tip" aria-hidden="true">
                    <small>index {r.index}</small>
                    <strong>{r.time}</strong>
                    <span>
                      ~{ord(r.place)} of {n(g.field)} in 2026 · Lavaredo 80K {r.lavaredo}
                    </span>
                  </span>
                </button>
                <strong>{r.time}</strong>
                <small>~{ord(r.place)}</small>
                {k === 'stretch' && <small className="rung-note">{tag[k]}</small>}
              </div>
            );
          })}
        </div>
      ) : (
        <table className="ladder-table">
          <thead>
            <tr>
              <th>Index</th>
              <th className="n">Finish</th>
              <th className="n">Place</th>
              <th className="n">Lavaredo 80K</th>
            </tr>
          </thead>
          <tbody>
            {g.ladder.map(r => {
              const k = kind(r.index);
              return (
                <tr key={r.index} className={k}>
                  <th scope="row">
                    {r.index}
                    {k && <small>{tag[k]}</small>}
                  </th>
                  <td className="n">{r.time}</td>
                  <td className="n">~{ord(r.place)}</td>
                  <td className="n">{r.lavaredo}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      )}
      <p className="caption">{g.note}</p>
    </section>
  );
}
