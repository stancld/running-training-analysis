"""Weeks, months and seasons over the whole history, plus the fitness curve.

Every Monday through the current week gets a Week, trained or not.
"""

import datetime as dt
import itertools
import math
from collections import defaultdict
from typing import TYPE_CHECKING, Any

from tl import config

if TYPE_CHECKING:
    from tl.data import Activity, Dataset


def week_start(d: dt.date) -> dt.date:
    return d - dt.timedelta(days=d.weekday())


def iso_label(d: dt.date) -> str:
    y, w, _ = week_start(d).isocalendar()
    return f"{y}-W{w:02d}"


class Period:
    """Shared aggregation over a list of activities."""

    label: str

    def __init__(self, start: dt.date, end: dt.date, acts: list[Activity]) -> None:
        self.start, self.end, self.acts = start, end, acts
        self.runs = [a for a in acts if a.is_run]
        self.run_h = sum(a.mins for a in self.runs) / 60
        self.run_km = sum(a.km for a in self.runs)
        self.run_vert = sum(a.vert for a in self.runs)
        self.bike_h = sum(a.mins for a in acts if a.group == config.SportGroup.BIKE) / 60
        self.gym_h = sum(a.mins for a in acts if a.group == config.SportGroup.GYM) / 60
        self.total_h = sum(a.mins for a in acts) / 60

    @property
    def days(self) -> int:
        return (self.end - self.start).days + 1

    @property
    def density(self) -> float:
        """Metres of climb per running hour — the R3 discriminator."""
        return self.run_vert / self.run_h if self.run_h else 0.0

    @property
    def run_days(self) -> int:
        return len({a.date for a in self.runs})

    @property
    def rest_days(self) -> int:
        return self.days - len({a.date for a in self.acts if a.mins >= 20})

    @property
    def longest_run(self) -> Activity | None:
        return max(self.runs, key=lambda a: a.mins) if self.runs else None

    @property
    def quality(self) -> list[Activity]:
        return [a for a in self.runs if a.type in config.QUALITY]

    @property
    def feels(self) -> list[float]:
        return [a.feel for a in self.runs if a.feel is not None]

    @property
    def mean_feel(self) -> float | None:
        f = self.feels
        return sum(f) / len(f) if f else None

    @property
    def partial(self) -> bool:
        return self.end > config.TODAY

    def zone_minutes(self, group: config.SportGroup = config.SportGroup.RUN) -> dict[str, Any]:
        """Minutes per HR zone for runs or rides, plus power-zone minutes for rides.

        An activity with a fetched stream splits its moving time by the stream's shares.
        A run without one counts whole in the zone of its average HR (measured, else
        modelled), which hides hard reps inside an easy session; rides have no fallback.
        """
        zones = config.ZONE_FILES[config.zone_file(self.start, group)]
        acts = [a for a in self.acts if a.group == group]
        out: dict[str, Any] = {
            "minutes": [0.0] * len(zones),
            "power": [0.0] * len(config.POWER_ZONES),
            "stream": 0.0,
            "measured": 0.0,
            "modelled": 0.0,
            "no_hr": 0.0,
        }
        for a in acts:
            if a.power and (secs := sum(a.power)):
                for i, s in enumerate(a.power):
                    out["power"][i] += a.mins * s / secs
            if a.zones and (secs := sum(a.zones)):
                out["stream"] += a.mins
                for i, s in enumerate(a.zones):
                    out["minutes"][i] += a.mins * s / secs
                continue
            hr = a.est_hr()
            if hr is None:
                out["no_hr"] += a.mins
                continue
            out["measured" if a.hr else "modelled"] += a.mins
            out["minutes"][config.zone_index(hr, zones)] += a.mins
        return out

    def hr_at_pace(self) -> dict[str, float] | None:
        """Mean easy/long HR and pace — the aerobic-drift read."""
        rows = []
        for a in self.runs:
            if a.type not in ("E", "L") or a.mins < 25 or not a.km:
                continue
            hr, pace = a.est_hr(), a.pace
            if hr and pace is not None:
                rows.append((hr, pace))
        if not rows:
            return None
        return {
            "hr": sum(r[0] for r in rows) / len(rows),
            "pace": sum(r[1] for r in rows) / len(rows),
        }


class Week(Period):
    prev: Week | None  # wired up by build_weeks
    chronic: float | None  # mean running hours of the up to 4 weeks before this one

    def __init__(self, start: dt.date, acts: list[Activity]) -> None:
        super().__init__(start, start + dt.timedelta(days=6), acts)
        self.label = iso_label(start)
        self.prev = None
        self.chronic = None

    @property
    def current(self) -> bool:
        return self.start <= config.TODAY <= self.end

    @property
    def wow(self) -> float | None:
        if self.prev is None or not self.prev.run_h:
            return None
        return self.run_h / self.prev.run_h

    @property
    def acwr(self) -> float | None:
        if not self.chronic:
            return None
        return self.run_h / self.chronic

    @property
    def back_to_back(self) -> tuple[float, float] | None:
        """First consecutive pair of 90+ minute days, before rounding individual runs."""
        minutes: defaultdict[dt.date, float] = defaultdict(float)
        for run in self.runs:
            minutes[run.date] += run.mins
        for a, b in itertools.pairwise(sorted(minutes)):
            if (b - a).days == 1 and min(minutes[a], minutes[b]) >= 90:
                return minutes[a], minutes[b]
        return None

    @property
    def flat_hard(self) -> list[str]:
        return sorted(
            {
                a.type
                for a in self.runs
                if a.type in config.BANNED_TYPES and a.vert_per_km < config.UPHILL_M_PER_KM
            }
        )

    def flags(self) -> list[tuple[str, str]]:
        """Guardrail violations, in the language of the plan's R1-R7."""
        out = []
        if self.partial:
            return out
        # Remove division noise at inclusive limits (2439 m / 8.13 h is exactly 300 m/h).
        if self.wow and round(self.wow, 12) > config.WOW_CAP and self.run_h > 3:
            out.append(("R1", f"week-over-week {self.wow:.2f}x > {config.WOW_CAP}"))
        if self.chronic == 0 and self.run_h > 3:
            out.append(("R2", "first running week after 4 weeks off"))
        elif self.acwr and round(self.acwr, 12) > config.ACWR_CAP and self.run_h > 3:
            out.append(("R2", f"ACWR {self.acwr:.2f} > {config.ACWR_CAP}"))
        if self.run_h > config.BIG_WEEK_H and round(self.density, 12) < config.VERT_FLOOR:
            out.append(("R3", f"{self.density:.0f} m/h on a {self.run_h:.1f} h week — flat volume"))
        if kinds := self.flat_hard:
            out.append(("R4", f"flat {'/'.join(kinds)} session this season"))
        if round(self.run_km, 12) > config.KM_CEILING:
            out.append(("R6", f"{self.run_km:.12g} km > {config.KM_CEILING:.0f} km ceiling"))
        if self.start.month in config.RISK_MONTHS and self.run_h > config.BIG_WEEK_H:
            out.append(("--", "big week inside the Dec-Apr injury window"))
        return out


class Month(Period):
    def __init__(self, year: int, month: int, acts: list[Activity]) -> None:
        last = dt.date(year + month // 12, month % 12 + 1, 1) - dt.timedelta(days=1)
        super().__init__(dt.date(year, month, 1), last, acts)
        self.label = f"{year}-{month:02d}"


class Season(Period):
    def __init__(self, year: int, acts: list[Activity]) -> None:
        super().__init__(dt.date(year, 1, 1), dt.date(year, 12, 31), acts)
        self.label = str(year)


def build_weeks(ds: Dataset) -> list[Week]:
    start, end = week_start(ds.first), week_start(max(ds.last, config.TODAY))
    by_week = defaultdict(list)
    for a in ds.activities:
        by_week[week_start(a.date)].append(a)
    weeks, w = [], start
    while w <= end:
        weeks.append(Week(w, by_week.get(w, [])))
        w += dt.timedelta(days=7)
    for i, wk in enumerate(weeks):
        wk.prev = weeks[i - 1] if i else None
        window = weeks[max(0, i - 4) : i]
        wk.chronic = sum(x.run_h for x in window) / len(window) if window else None
    return weeks


def build_months(ds: Dataset) -> list[Month]:
    by_month = defaultdict(list)
    for a in ds.activities:
        by_month[(a.date.year, a.date.month)].append(a)
    return [Month(y, m, by_month[(y, m)]) for y, m in sorted(by_month)]


def build_seasons(ds: Dataset) -> list[Season]:
    by_year = defaultdict(list)
    for a in ds.activities:
        by_year[a.date.year].append(a)
    return [Season(y, by_year[y]) for y in sorted(by_year)]


def fitness_curve(ds: Dataset, load: dict[dt.date, float]) -> dict[dt.date, dict[str, float]]:
    """Exponential CTL/ATL/TSB over daily load units.

    CTL tau=42 d (fitness) and ATL tau=7 d (fatigue) close each day; TSB (form)
    is the freshness going into the day, yesterday's CTL - ATL, as in Banister's
    model and the TrainingPeaks PMC. Absolute numbers depend on the load model in
    config.LOAD_RATIO; the shape is what carries information.
    """
    ctl = atl = 0.0
    kc, ka = 1 - math.exp(-1 / config.CTL_TAU), 1 - math.exp(-1 / config.ATL_TAU)
    out, d = {}, ds.first
    while d <= max(ds.last, config.TODAY):
        v, tsb = load.get(d, 0.0), ctl - atl
        ctl += (v - ctl) * kc
        atl += (v - atl) * ka
        out[d] = {"ctl": ctl, "atl": atl, "tsb": tsb}
        d += dt.timedelta(days=1)
    return out


def monotony(load: dict[dt.date, float], week: Week) -> float | None:
    """Foster monotony: mean daily load over its standard deviation."""
    vals = [load.get(week.start + dt.timedelta(days=i), 0.0) for i in range(7)]
    mean = sum(vals) / 7
    sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / 7)
    return mean / sd if sd > 0.01 else None
