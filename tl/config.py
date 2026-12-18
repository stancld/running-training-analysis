"""Paths, sport taxonomy, guardrail thresholds and the HR and load models.

The thresholds come from Dan's own injury history, not textbook defaults.
"""

import datetime as dt
from enum import StrEnum
from pathlib import Path

DATA = Path(__file__).absolute().parent.parent / "data"


def path(name: str) -> Path:
    return DATA / name


class SportGroup(StrEnum):
    RUN = "run"
    BIKE = "bike"
    GYM = "gym"
    HIKE = "hike"
    OTHER = "other"


RUN = {"Run", "TrailRun", "RACE_Run"}
BIKE = {"Ride", "VirtualRide"}
STRENGTH = {"Gym", "Workout", "Yoga"}
HIKE = {"Hike", "Snowshoe", "Climb", "AlpineSki", "NordicSki"}

# Anything else (walks, swims) groups as "other".
GROUPS = [
    (SportGroup.RUN, RUN),
    (SportGroup.BIKE, BIKE),
    (SportGroup.GYM, STRENGTH),
    (SportGroup.HIKE, HIKE),
]


def group_of(sport: str) -> SportGroup:
    for name, members in GROUPS:
        if sport in members:
            return name
    return SportGroup.OTHER


# Daniels session types (E L T I R M F S RACE) as Dan writes them in his titles.
QUALITY = {"T", "I", "R", "M", "F", "RACE"}

WOW_CAP = 1.25  # R1/R2 — max week-over-week running-hour ratio
# Acute week over the mean of the 4 weeks before it. Uncoupled (Lolli 2019), so the week
# does not dilute its own baseline; 1.44 is as strict as the old coupled 1.30.
ACWR_CAP = 1.44  # acute (1 wk) : chronic (previous 4 wk) running hours
VERT_FLOOR = 300  # R3 — m of climb per running hour on big weeks
BIG_WEEK_H = 8.0
KM_CEILING = 100.0  # R6 — hard weekly running-kilometre ceiling
RISK_MONTHS = (12, 1, 2, 3, 4)  # Dec-Apr: 6 of 9 overuse onsets
BANNED_TYPES = {"I", "R"}  # R4 — no interval/repetition work this season
UPHILL_M_PER_KM = 20  # R4 uses the whole session, not the week's climb.

# Stream caches store seconds per band, not samples. Keep the original bands for
# runs before the Monday of the lab test. Each upper bound is inclusive.
COROS_START = dt.date(2026, 12, 14)
STRAVA_HR_ZONES = (
    ("Z1", "Recovery", 139),
    ("Z2", "Endurance", 163),
    ("Z3", "Tempo", 173),
    ("Z4", "Threshold", 181),
    ("Z5", "Anaerobic", None),
)
HR_ZONES = (
    ("Z1", "Recovery", 139),
    ("Z2", "Aerobic endurance", 160),
    ("Z3", "Aerobic power", 174),
    ("Z4", "Threshold", 183),
    ("Z5", "Anaerobic endurance", 188),
    ("Z6", "Anaerobic power", None),
)
# Cycling zones from Garmin: HR, and power from the ride's watts stream.
BIKE_HR_ZONES = (
    ("Z1", "Warm up", 127),
    ("Z2", "Easy", 152),
    ("Z3", "Aerobic", 167),
    ("Z4", "Threshold", 173),
    ("Z5", "Maximum", None),
)
POWER_ZONES = (
    ("Z1", "Active recovery", 155),
    ("Z2", "Endurance", 211),
    ("Z3", "Tempo", 254),
    ("Z4", "Threshold", 296),
    ("Z5", "VO2 max", 339),
    ("Z6", "Anaerobic", 424),
    ("Z7", "Neuromuscular", None),
)

ZONE_FILES = {
    "zones.csv": STRAVA_HR_ZONES,
    "coros_zones.csv": HR_ZONES,
    "ride_zones.csv": BIKE_HR_ZONES,
}


def zone_file(day: dt.date, group: SportGroup) -> str:
    if group == SportGroup.BIKE:
        return "ride_zones.csv"
    return "coros_zones.csv" if day >= COROS_START else "zones.csv"


def zone_index(value: float, zones: tuple[tuple[str, str, int | None], ...]) -> int:
    """Index of the zone whose inclusive top `value` stays under; the last zone is open."""
    return next(i for i, (*_, top) in enumerate(zones) if top is None or value <= top)


# HR = 81.2 + 21.1*ln(relative_effort per hour); r=0.91, +-3.5 bpm, n=46
HR_A, HR_B = 81.2, 21.1

# Load-unit model. Strava relative_effort is a TRIMP-like quantity and is the
# anchor; sports without it are scored as a fraction of a running minute.
# These ratios are estimates, not measurements — read trends, not levels.
LOAD_RATIO = {
    SportGroup.RUN: 1.00,
    SportGroup.BIKE: 0.75,
    SportGroup.GYM: 0.50,
    SportGroup.HIKE: 0.60,
    SportGroup.OTHER: 0.0,
}
CTL_TAU, ATL_TAU = 42, 7

TODAY = dt.datetime.now().astimezone().date()
