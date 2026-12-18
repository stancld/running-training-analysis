"""End to end: a CSV cache through the `tl site` command into the page payload.

Each test points tl at its own cache in a temp dir, so Dan's real data/ is never touched.
Expected values are worked out by hand from the rows, not read back from tl.
"""

import base64
import datetime as dt
import hashlib
import json
import secrets
import subprocess
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from scripts import fetch_zones
from tl import cli, config

ROOT = Path(__file__).resolve().parents[1]


def test_refresh_appends_uploaded_activities_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    today = dt.datetime.now(fetch_zones.ZoneInfo("Europe/Prague")).date()
    seed = today - dt.timedelta(days=10)
    original = f"date,sport,km,min,vert\n{seed},Run,9.1,51,240\n"
    (tmp_path / "activities.csv").write_text(original)
    manual = (
        f"date,name,note\n{today},,Calves felt good\n"
        f"{today - dt.timedelta(days=1)},Reviewed run,Keep this note\n"
    )
    (tmp_path / "notes.csv").write_text(manual)
    monkeypatch.setattr(config, "DATA", tmp_path)
    monkeypatch.setattr(fetch_zones, "TOKEN_FILE", tmp_path / "token")
    monkeypatch.setattr(fetch_zones.sys, "argv", ["fetch_zones.py", "--refresh"])
    monkeypatch.setenv("STRAVA_CLIENT_ID", "client")
    monkeypatch.setenv("STRAVA_CLIENT_SECRET", "secret")
    monkeypatch.setenv("STRAVA_REFRESH_TOKEN", "initial")
    monkeypatch.delenv("TRAINING_STATE_KEY", raising=False)

    def activity(ident: int, ago: int, minutes: int) -> dict[str, Any]:
        return {
            "id": ident,
            "start_date_local": f"{today - dt.timedelta(days=ago)}T12:00:00Z",
            "sport_type": "Run",
            "distance": 12345,
            "moving_time": minutes * 60,
            "total_elevation_gain": 321,
            "average_heartrate": 147,
            "has_heartrate": True,
            "name": f"Session {ident}",
            "description": "Private description: never export this",
        }

    activities = [
        activity(1, 10, 51),
        activity(2, 8, 64),
        activity(3, 1, 37),
        activity(4, 0, 22),
        activity(6, 1, 29),
        activity(7, -1, 18),  # future-dated activities are not eligible
    ]
    activities[3]["name"] = "Easy + 8×10″ uphill sprints"
    activities[2].update(total_elevation_gain=0, trainer=True)
    activities[4].update(total_elevation_gain=0, trainer=True)
    detail_requests = []
    details = {
        3: {
            "total_elevation_gain": 0,
            "laps": [{"total_elevation_gain": 122.5}, {"total_elevation_gain": 300.5}],
        },
        6: {"total_elevation_gain": 0},
    }

    def request(url: str, token: str | None = None, data: dict | None = None) -> Any:  # noqa: ANN401, ARG001
        if url.endswith("/oauth/token"):
            return {"access_token": "access", "refresh_token": "rotated"}
        if url.endswith("/laps"):
            return [{"total_elevation_gain": 80}, {"total_elevation_gain": None}]
        if "/activities/" in url and "/streams?" not in url:
            ident = int(url.rsplit("/", maxsplit=1)[-1])
            detail_requests.append(ident)
            return details[ident]
        if "/streams?" in url:
            ident = int(url.split("/activities/")[1].split("/", maxsplit=1)[0])
            minutes = next(a["moving_time"] for a in activities if a["id"] == ident)
            return {
                "time": {"data": [0, minutes]},
                "heartrate": {"data": [147, 147]},
            }
        query = fetch_zones.urllib.parse.parse_qs(fetch_zones.urllib.parse.urlparse(url).query)
        after = int(query["after"][0])
        # An implementation that fetches plan-period or full history fails here.
        assert after >= int(dt.datetime.combine(seed, dt.time(), dt.UTC).timestamp())
        if query["page"] == ["1"]:
            return activities
        # A new upload can shift an activity across two page boundaries.
        return [activities[1]] if query["page"] == ["2"] else []

    monkeypatch.setattr(fetch_zones, "_call", request)
    assert fetch_zones.main() == 0
    assert next(a for a in fetch_zones.data.Dataset.load().activities if a.mins == 22).name == (
        "Easy + 8×10″ uphill sprints"
    )
    activities.append(activity(5, 4, 42))  # late upload inside the overlap
    activities.append(activity(8, 0, 17))  # another workout uploaded later today
    activities[-1]["sport_type"] = "Workout"
    activities[3]["name"] = "Easy + 8×10″ uphill sprints (full recovery)"
    assert fetch_zones.main() == 0
    snapshot = (tmp_path / "activities.csv").read_bytes()
    titles = (tmp_path / "strava_titles.csv").read_bytes()
    laps = (tmp_path / "strava_laps.csv").read_bytes()
    assert fetch_zones.main() == 0
    assert (tmp_path / "strava_laps.csv").read_bytes() == laps
    assert (tmp_path / "activities.csv").read_bytes() == snapshot
    assert (tmp_path / "strava_titles.csv").read_bytes() == titles
    assert (tmp_path / "notes.csv").read_text() == manual
    assert snapshot.decode().startswith(original)
    dataset = fetch_zones.data.Dataset.load()
    assert sorted(a.mins for a in dataset.activities) == [17, 22, 29, 37, 42, 51, 64]
    assert sorted(detail_requests) == [3, 6, 6, 6]
    assert {a.mins: a.vert for a in dataset.activities if a.mins in (37, 29)} == {37: 423, 29: 0}
    assert [(a.date, a.group) for a in dataset.activities if a.mins == 17] == [(today, "gym")]
    for a in dataset.activities:
        if a.date != seed and a.is_run:
            assert a.zones is not None
            assert sum(a.zones) == a.mins * 60
    assert [(a.km, a.vert, a.hr) for a in dataset.activities if a.mins == 42] == [
        (12.345, 321, 147)
    ]
    assert {a.mins: (a.name, a.note) for a in dataset.activities} == {
        17: ("Session 8", None),
        22: ("Easy + 8×10″ uphill sprints (full recovery)", "Calves felt good"),
        29: ("Session 6", None),
        37: ("Reviewed run", "Keep this note"),
        42: ("Session 5", None),
        51: (None, None),
        64: ("Session 2", None),
    }
    out = tmp_path / "payload.json"
    assert cli.main(["site", str(out)]) == 0
    payload = json.loads(out.read_text())
    today_acts = next(
        d["acts"] for w in payload["diary"] for d in w["days"] if d["date"] == today.isoformat()
    )
    assert [a["name"] for a in today_acts] == [
        "Easy + 8×10″ uphill sprints (full recovery)",
        "Session 8",
    ]
    assert "Private description" not in out.read_text()
    assert "Private description" not in titles.decode()
    assert (tmp_path / "token").read_text() == "rotated"
    assert (tmp_path / "token").stat().st_mode & 0o777 == 0o600

    # Strava may correct a zero after import, in the summary or only in the detail.
    activities[2]["total_elevation_gain"] = 456
    details[6]["total_elevation_gain"] = 237
    assert fetch_zones.main() == 0
    assert (tmp_path / "activities.csv").read_bytes() == snapshot
    runs = fetch_zones.data.Dataset.load().activities
    assert [(a.name, a.vert) for a in runs if a.mins in (37, 29)] == [
        ("Reviewed run", 456),
        ("Session 6", 237),
    ]


def test_refresh_stops_when_rotated_token_cannot_be_checkpointed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    original = "date,sport,km,min,vert\n2026-09-01,Run,10,60,300\n"
    (tmp_path / "activities.csv").write_text(original)
    monkeypatch.setattr(config, "DATA", tmp_path)
    monkeypatch.setattr(fetch_zones, "TOKEN_FILE", tmp_path / "token")
    monkeypatch.setattr(fetch_zones.sys, "argv", ["fetch_zones.py", "--refresh"])
    monkeypatch.setenv("STRAVA_CLIENT_ID", "client")
    monkeypatch.setenv("STRAVA_CLIENT_SECRET", "secret")
    monkeypatch.setenv("STRAVA_REFRESH_TOKEN", "initial")
    monkeypatch.setenv("TRAINING_STATE_KEY", secrets.token_hex(32))
    monkeypatch.setenv("GNUPGHOME", str(tmp_path / "gnupg"))
    (tmp_path / "gnupg").mkdir(mode=0o700)
    monkeypatch.setattr(fetch_zones, "STATE_HEAD", tmp_path / "head.json")
    (tmp_path / "head.json").write_text('{"name":"main","target":{"oid":"seed"}}')
    monkeypatch.setattr(
        fetch_zones,
        "_call",
        lambda *_args, **_kwargs: {"access_token": "access", "refresh_token": "rotated"},
    )

    def denied(*args: Any, **kwargs: Any) -> None:  # noqa: ANN401, ARG001
        raise subprocess.CalledProcessError(1, "gh")

    monkeypatch.setattr(fetch_zones, "_github", denied)
    with pytest.raises(subprocess.CalledProcessError):
        fetch_zones.main()
    assert (tmp_path / "activities.csv").read_text() == original
    assert not (tmp_path / "strava_sync.json").exists()
    assert (tmp_path / "token").read_text() == "rotated"


def test_private_checkpoint_encrypts_and_rejects_stale_writes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cache = tmp_path / "seed"
    cache.mkdir()
    original = b"date,sport,km,min,vert\n2026-09-01,Run,10,60,300\n"
    (cache / "activities.csv").write_bytes(original)
    token = tmp_path / "token"
    token.write_text("private-refresh-token")
    monkeypatch.setattr(config, "DATA", cache)
    monkeypatch.setattr(fetch_zones, "TOKEN_FILE", token)
    monkeypatch.setattr(fetch_zones, "STATE_HEAD", tmp_path / "head.json")
    key = secrets.token_hex(32)
    monkeypatch.setenv("TRAINING_STATE_KEY", key)
    monkeypatch.setenv("GNUPGHOME", str(tmp_path / "gnupg"))
    (tmp_path / "gnupg").mkdir(mode=0o700)
    remote: dict[str, bytes] = {}
    head = "initial"
    private = False

    def oid(blob: bytes) -> str:
        return hashlib.sha1(b"blob %d\0" % len(blob) + blob, usedforsecurity=False).hexdigest()

    def github(args: list[str], payload: dict | None = None) -> bytes:
        nonlocal head
        if payload is None:
            if "Accept: application/vnd.github.raw+json" in args:
                raise subprocess.CalledProcessError(1, "gh", stderr=b"invalid UTF-8 string")
            if "/contents/" in args[0]:
                # GitHub serves NUL-free blobs, like a short token ciphertext, as UTF-8 text.
                name = args[0].split("/contents/")[1].split("?")[0]
                return remote[name].decode(errors="replace").encode()
            return next(blob for blob in remote.values() if oid(blob) in args[0])
        if "variables" not in payload:
            return json.dumps(
                {
                    "data": {
                        "repository": {
                            "isPrivate": private,
                            "defaultBranchRef": {"name": "main", "target": {"oid": head}},
                            "cache": {"oid": oid(remote["cache.tar.gz.gpg"])} if remote else None,
                            "token": {"oid": oid(remote["refresh-token.gpg"])} if remote else None,
                        }
                    }
                }
            ).encode()
        mutation = payload["variables"]["input"]
        if mutation["expectedHeadOid"] != head or mutation["branch"].get("branchName") != "main":
            raise subprocess.CalledProcessError(1, "gh")
        remote.update(
            {
                f["path"]: base64.b64decode(f["contents"])
                for f in mutation["fileChanges"]["additions"]
            }
        )
        head += "-next"
        return json.dumps(
            {
                "data": {
                    "createCommitOnBranch": {
                        "commit": {
                            "oid": head,
                            "signature": {"isValid": True},
                        }
                    }
                }
            }
        ).encode()

    monkeypatch.setattr(fetch_zones, "_github", github)
    monkeypatch.setattr(fetch_zones.sys, "argv", ["fetch_zones.py", "--seed"])
    with pytest.raises(SystemExit, match="must be private"):
        fetch_zones.main()
    assert not remote
    private = True
    assert fetch_zones.main() == 0
    assert set(remote) == {"cache.tar.gz.gpg", "refresh-token.gpg"}
    assert all(original not in blob and token.read_bytes() not in blob for blob in remote.values())
    with pytest.raises(SystemExit, match="already seeded"):
        fetch_zones.main()

    restored = tmp_path / "restored"
    monkeypatch.setattr(config, "DATA", restored)
    monkeypatch.setattr(fetch_zones.sys, "argv", ["fetch_zones.py", "--restore"])
    monkeypatch.setenv("TRAINING_STATE_KEY", secrets.token_hex(32))
    with pytest.raises(subprocess.CalledProcessError) as failure:
        fetch_zones.main()
    diagnostic = " ".join(failure.value.__notes__)
    assert "DECRYPTION_FAILED" in diagnostic
    assert token.read_text() not in diagnostic
    assert key not in diagnostic
    assert not list(restored.iterdir())
    monkeypatch.setenv("TRAINING_STATE_KEY", key)
    # Hosted runners decrypt first, without a pre-existing GnuPG keyring directory.
    monkeypatch.setenv("GNUPGHOME", str(tmp_path / "fresh-runner-gnupg"))
    assert fetch_zones.main() == 0
    assert (restored / "activities.csv").read_bytes() == original
    assert token.read_text() == "private-refresh-token"
    with pytest.raises(SystemExit, match="empty raw-cache"):
        fetch_zones.main()

    monkeypatch.setattr(fetch_zones.sys, "argv", ["fetch_zones.py", "--save"])
    assert fetch_zones.main() == 0
    previous = remote.copy()
    head += "-concurrent-write"
    (restored / "notes.csv").write_text("date,name,note\n2026-09-01,Run,local note\n")
    with pytest.raises(subprocess.CalledProcessError):
        fetch_zones.main()
    assert remote == previous


@pytest.fixture
def site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[], dict[str, Any]]:
    """Run `tl site` on the cache in tmp_path and return the payload."""
    monkeypatch.setattr(config, "DATA", tmp_path)

    def run() -> dict[str, Any]:
        out = tmp_path / "payload.json"
        assert cli.main(["site", str(out)]) == 0
        return json.loads(out.read_text())

    return run


def test_treadmill_elevation_replaces_ascent_without_losing_titles(
    tmp_path: Path, site: Callable[[], dict[str, Any]], monkeypatch: pytest.MonkeyPatch
) -> None:
    original = (
        "date,sport,km,min,vert\n"
        "2026-09-04,Run,9.8,60,0\n"
        "2026-09-04,Run,5,35,150\n"
        "2026-09-04,VirtualRide,20,40,300\n"
        "2026-09-05,Run,6,25,0\n"
        "2026-09-05,VirtualRide,15,30,0\n"
    )
    (tmp_path / "activities.csv").write_text(original)
    title = "3x15’ uphill (2’ walking rest) 950m⬆️"
    (tmp_path / "strava_titles.csv").write_text(
        "date,id,sport,km,min,vert,name\n"
        f"2026-09-04,123,Run,9.8,60,0,{title}\n"
        "2026-09-04,124,Run,5,35,150,Trail 200m⬆️\n"
        "2026-09-05,125,Run,6,25,0,6×400m + 200m recovery\n"
        "2026-09-05,126,VirtualRide,15,30,0,Ride 600m⬆️\n"
    )
    monkeypatch.setattr(config, "TODAY", dt.date(2026, 9, 6))
    monkeypatch.delenv("TRAINING_STATE_KEY", raising=False)

    assert site()["diary"][0]["days"][4]["acts"][0]["vert"] == 0
    (tmp_path / "strava_laps.csv").write_text(
        "date,id,vert\n2026-09-04,123,810\n2026-09-04,124,456\n"
    )
    initial = site()
    assert initial["diary"][0]["days"][4]["acts"][0]["vert"] == 810
    assert (initial["weeks"][0]["vert"], initial["weeks"][0]["density"]) == (960, 480)
    assert initial["months"][0]["run_vert"] == 960
    for elevation in ("700", "618", "618"):
        monkeypatch.setattr(
            fetch_zones.sys,
            "argv",
            ["fetch_zones.py", "--set-elevation", "2026-09-04", title, elevation],
        )
        assert fetch_zones.main() == 0
    assert (tmp_path / "activities.csv").read_text() == original
    p = site()
    w = p["diary"][0]
    assert (w["run_vert"], p["weeks"][0]["vert"]) == (768, 768)
    assert [(a["name"], a["vert"]) for d in w["days"] for a in d["acts"]] == [
        (title, 618),
        ("Trail 200m⬆️", 150),
        (None, 300),
        ("6×400m + 200m recovery", 0),
        ("Ride 600m⬆️", 0),
    ]
    # A failed lookup must not change an already confirmed correction.
    corrections = (tmp_path / "elevation.csv").read_bytes()
    monkeypatch.setattr(
        fetch_zones.sys,
        "argv",
        ["fetch_zones.py", "--set-elevation", "2026-09-04", "Missing run", "900"],
    )
    with pytest.raises(ValueError, match="exactly one named run"):
        fetch_zones.main()
    assert (tmp_path / "elevation.csv").read_bytes() == corrections


def test_payload_carries_the_cache(
    tmp_path: Path, site: Callable[[], dict[str, Any]], monkeypatch: pytest.MonkeyPatch
) -> None:
    # The cache CI and the Playwright tests use, plus a stray header from hand-appending.
    subprocess.run([ROOT / "scripts" / "synthetic_cache.sh", tmp_path], check=True)
    with (tmp_path / "activities.csv").open("a") as fh:
        fh.write("date,sport,km,min,vert\n")
    monkeypatch.setattr(config, "TODAY", dt.date(2026, 9, 21))
    p = site()
    current = [w for w in p["diary"] if w["current"]]
    assert len(current) == 1
    assert (current[0]["start"], current[0]["run_h"], current[0]["run_km"]) == ("2026-09-21", 0, 0)
    assert p["weeks"][-1]["current"] is True

    week = {w["start"]: w for w in p["weeks"]}
    race, ride = week["2026-08-31"], week["2026-09-07"]
    assert (race["run_h"], race["km"]) == (6.08, 69.6)  # 55 + 70 + 240 min; 10 + 12 + 47.6 km
    # No weeks before the race week: WoW and ACWR are undefined (null); after the ride week, a real 0.
    assert (race["wow"], race["acwr"]) == (None, None)
    assert (ride["wow"], ride["acwr"]) == (0.0, 0.0)

    acts = [a for d in p["diary"][0]["days"] for a in d["acts"]]
    assert {"type": "RACE", "mins": 240, "km": 47.6} in [
        {k: a[k] for k in ("type", "mins", "km")} for a in acts
    ]

    # The race splits by its stream (2 h Z2, 1 h Z3, 30 min each Z4 and Z5), not its 162 bpm
    # average; the other runs count whole in Z2, modelled from relative effort (146, 156 bpm).
    p1 = p["zones"]["phases"][0]
    run, bike = p1["run"], p1["bike"]
    assert run["minutes"] == [0, 245, 60, 30, 30]
    assert (run["stream"], run["measured"], run["modelled"]) == (240, 0, 125)
    # The 90-min ride splits 30/45/15 min by HR and 60/20/10 min by power (Garmin zones);
    # the 60-min ride has no stream and no HR fallback.
    assert (bike["minutes"], bike["power"]) == ([30, 45, 15, 0, 0], [0, 60, 20, 10, 0, 0, 0])
    assert (bike["stream"], bike["no_hr"]) == (90, 60)

    with (tmp_path / "activities.csv").open("a") as fh:
        fh.write("2026-09-21,Workout,0,25,0\n")
    current = next(w for w in site()["diary"] if w["current"])
    assert (current["start"], current["run_h"], current["gym_h"]) == ("2026-09-21", 0, 0.42)
    assert current["days"][0]["acts"][0]["sport"] == "Workout"


def test_coros_test_week_uses_new_streams_without_relabelling_old_ones(
    tmp_path: Path, site: Callable[[], dict[str, Any]], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(config, "TODAY", dt.date(2026, 12, 16))
    (tmp_path / "activities.csv").write_text(
        "date,sport,km,min,vert\n2026-12-13,Run,5,25,0\n2026-12-14,Run,2,10,0\n"
        "2026-12-15,TrailRun,4,24,90\n2026-12-15,Ride,15,30,0\n"
    )
    old = "date,min,z1,z2,z3,z4,z5\n2026-12-13,25,0,1200,0,0,300\n2026-12-14,10,0,600,0,0,0\n"
    (tmp_path / "zones.csv").write_text(old)
    (tmp_path / "hr.csv").write_text("date,min,hr\n2026-12-15,24,162\n")
    (tmp_path / "ride_zones.csv").write_text(
        "date,min,z1,z2,z3,z4,z5,p1,p2,p3,p4,p5,p6,p7\n"
        "2026-12-15,30,0,0,0,0,1800,0,1800,0,0,0,0,0\n"
    )
    calls = []

    def stream(url: str, token: str) -> dict:  # noqa: ARG001
        calls.append(url)
        return {
            "time": {"data": list(range(0, 661, 60))},
            "heartrate": {"data": [0, 139, 140, 160, 161, 174, 175, 183, 184, 188, 189, 190]},
            "moving": {"data": [True] * 11 + [False]},
        }

    monkeypatch.setattr(fetch_zones, "_call", stream)
    acts = [
        {
            "id": i,
            "sport_type": "Run",
            "has_heartrate": True,
            "moving_time": mins * 60,
            "start_date_local": f"2026-12-{i}T10:00:00",
        }
        for i, mins in ((13, 25), (14, 10))
    ]
    monkeypatch.delenv("TRAINING_STATE_KEY", raising=False)
    monkeypatch.setattr(fetch_zones.sys, "argv", ["fetch_zones.py"])
    monkeypatch.setattr(fetch_zones, "_access_token", lambda: "test")
    monkeypatch.setattr(fetch_zones, "_activities", lambda *_: acts)
    assert fetch_zones.main() == 0
    assert fetch_zones.main() == 0
    assert len(calls) == 1
    assert "/activities/14/" in calls[0]
    assert (tmp_path / "zones.csv").read_text() == old
    zones = site()["zones"]
    assert [b["hi"] for b in zones["bands"]] == [139, 160, 174, 183, 188, None]
    assert [b["hi"] for b in zones["strava_bands"]] == [139, 163, 173, 181, None]
    before, after = zones["phases"][-2:]
    assert (before["end"], after["start"], after["current"]) == ("2026-12-13", "2026-12-14", True)
    assert before["run"]["minutes"] == [0, 20, 0, 0, 5]
    assert after["run"]["minutes"] == [1, 2, 26, 2, 2, 1]
    assert (after["run"]["stream"], after["run"]["measured"]) == (10, 24)
    assert after["weeks"][0]["run"] == after["run"]
    assert after["bike"]["minutes"] == [0, 0, 0, 0, 30]


def test_slapy_race_week_is_separate_from_recovery(
    tmp_path: Path, site: Callable[[], dict[str, Any]], monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "activities.csv").write_text(
        "date,sport,km,min,vert\n"
        "2026-10-18,Run,5,30,100\n"
        "2026-10-24,RACE_Run,47,240,1900\n"
        "2026-10-25,Ride,30,90,200\n"
        "2026-10-26,Run,10,60,150\n"
    )
    (tmp_path / "hr.csv").write_text(
        "date,min,hr\n2026-10-18,30,130\n2026-10-24,240,170\n2026-10-26,60,145\n"
    )
    (tmp_path / "ride_zones.csv").write_text(
        "date,min,z1,z2,z3,z4,z5,p1,p2,p3,p4,p5,p6,p7\n"
        "2026-10-25,90,1800,3600,0,0,0,0,5400,0,0,0,0,0\n"
    )
    monkeypatch.setattr(config, "TODAY", dt.date(2026, 10, 26))
    p = site()
    build, race, recovery = p["zones"]["phases"]
    assert (build["start"], build["end"]) == ("2026-08-31", "2026-10-18")
    assert (race["name"], race["start"], race["end"], race["current"]) == (
        "Slapy race",
        "2026-10-19",
        "2026-10-25",
        False,
    )
    assert (recovery["phase"], recovery["start"], recovery["end"], recovery["current"]) == (
        "P2",
        "2026-10-26",
        "2026-11-29",
        True,
    )
    assert [w["index"] for w in build["weeks"]] == list(range(1, 8))
    assert [w["index"] for w in race["weeks"]] == [8]
    assert [w["index"] for w in recovery["weeks"]] == [9]
    assert [z["run"]["minutes"] for z in (build, race, recovery)] == [
        [30, 0, 0, 0, 0],
        [0, 0, 240, 0, 0],
        [0, 60, 0, 0, 0],
    ]
    assert race["bike"]["minutes"] == [30, 60, 0, 0, 0]
    assert race["bike"]["power"] == [0, 90, 0, 0, 0, 0, 0]
    assert recovery["bike"]["minutes"] == [0] * 5
    assert p["plan"][7]["phase"] == race["phase"]
    assert (
        next(w for w in p["diary"] if w["start"] == "2026-10-19")["plan"]["phase"] == race["phase"]
    )
    # Reclassification must not redistribute weekly targets or shift later phases.
    assert [(w["km"], w["vert"]) for w in p["plan"][7:]] == [
        (51, 1480),
        (40, None),
        (40, None),
        (70, None),
        (70, None),
        (75, 2302),
        (75, 3227),
        (80, 3442),
        (80, 2250),
        (80, 2250),
        (75, 2100),
        (85, 2400),
        (85, 2400),
        (85, 2400),
        (89, 2500),
        (94, 2500),
        (84, 2400),
        (94, 2500),
        (99, 2500),
        (84, 2400),
        (63, 1650),
        (34, 900),
    ]
    assert (p["plan"][13]["phase"], p["plan"][13]["start"]) == ("P3", "2026-11-30")


def test_planner_uses_unrounded_runs_even_before_the_week_closes(
    tmp_path: Path, site: Callable[[], dict[str, Any]], monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "activities.csv").write_text(
        "date,sport,km,min,vert\n"
        "2026-12-07,Run,12,89.6,240\n"
        "2026-12-08,Run,16,92,0\n"
        "2026-12-14,Run,12,60,239\n"
        "2026-12-14,Run,6,30,100\n"
        "2026-12-15,Run,16,92,500\n"
        "2026-12-17,Run,66.04,300,1800\n"
    )
    (tmp_path / "labels.csv").write_text(
        "date,type,feel\n2026-12-07,R,\n2026-12-08,T,\n2026-12-14,I,\n"
    )
    monkeypatch.setattr(config, "TODAY", dt.date(2026, 12, 18))
    p = site()
    last, current = p["diary"][-2:]
    assert last["back_to_back"] is None
    assert last["flat_hard"] == []
    assert current["back_to_back"] == [90, 92]
    assert current["flat_hard"] == ["I"]
    assert current["flags"] == []
    assert p["weeks"][-1]["km"] == 100.04
    monkeypatch.setattr(config, "TODAY", dt.date(2026, 12, 21))
    assert {"R4", "R6"} <= set(site()["weeks"][-2]["flags"])


def test_guardrails_fire_past_the_limit_not_at_it(
    tmp_path: Path, site: Callable[[], dict[str, Any]]
) -> None:
    # 4.5, 4.5, 5, 6 h, then 7.2 h: ACWR 7.2 / mean(4.5, 4.5, 5, 6) = exactly 1.44, at its cap.
    # 9 h: WoW exactly 1.25 and exactly 100 km, but ACWR 9 / 5.675 = 1.59.
    # 11.7 h: WoW 1.30, ACWR 11.7 / 6.8 = 1.72, 101 km. Climb keeps R3 quiet; Jun-Aug is outside
    # Dec-Apr. Then four empty weeks: a 4 h week after them has no baseline and still flags R2.
    (tmp_path / "activities.csv").write_text(
        "date,sport,km,min,vert\n"
        "2026-06-06,Run,40.0,270,1000\n"
        "2026-06-13,Run,40.0,270,1000\n"
        "2026-06-20,Run,45.0,300,1000\n"
        "2026-06-27,Run,55.0,360,1500\n"
        "2026-07-04,Run,70.0,432,2000\n"
        "2026-07-11,Run,100.0,540,3000\n"
        "2026-07-18,Run,101.0,702,3600\n"
        "2026-08-22,Run,40.0,240,1000\n"
        # At 8.13 h, 2439 m is exactly 300 m/h. One metre less flags R3.
        "2026-08-29,Run,80,487.8,2439\n"
        "2026-09-05,Run,80,487.8,2438\n"
    )
    weeks = site()["weeks"]
    assert {w["start"]: w["acwr"] for w in weeks}["2026-06-29"] == 1.44  # coupled, it read 1.27
    flags = {w["start"]: w["flags"] for w in weeks if w["flags"]}
    assert flags == {
        "2026-07-06": ["R2"],
        "2026-07-13": ["R1", "R2", "R6"],
        "2026-08-17": ["R2"],
        "2026-08-24": ["R1", "R2"],
        "2026-08-31": ["R2", "R3"],
    }


def test_form_is_freshness_going_into_the_day(
    tmp_path: Path, site: Callable[[], dict[str, Any]], monkeypatch: pytest.MonkeyPatch
) -> None:
    # No relative effort, so a running minute is 0.35 load units: 35 on Saturday, 70 on Sunday.
    # CTL/ATL close each day with gains 1 - e^(-1/42) = 0.02353 and 1 - e^(-1/7) = 0.13312.
    monkeypatch.setattr(config, "TODAY", dt.date(2026, 6, 8))
    (tmp_path / "activities.csv").write_text(
        "date,sport,km,min,vert\n2026-06-06,Run,20.0,100,500\n2026-06-07,Run,40.0,200,1000\n"
    )
    fit = {f["date"]: f for f in site()["fitness"]}
    # Sunday's form is Saturday's close (0.82 - 4.66), not after Sunday's long run (2.45 - 13.36).
    assert fit["2026-06-07"] == {"date": "2026-06-07", "ctl": 2.5, "atl": 13.4, "tsb": -3.8}
    assert fit["2026-06-08"] == {"date": "2026-06-08", "ctl": 2.4, "atl": 11.6, "tsb": -10.9}
