#!/usr/bin/env python3
"""Pull new runs from Garmin Connect into data/runs.json.

- Reads tokens from the GARMIN_TOKENS env var (base64, from auth_setup.py).
- Only stores a whitelisted set of summary + lap fields. No GPS coordinates and
  no activity names (Garmin names often contain your city) are ever saved.
- If nothing new is found, files are left untouched and the script exits 0.
- If Garmin refreshed the tokens during this run, the new base64 string is
  written to .tokens_refreshed (git-ignored) so the workflow can update the
  GARMIN_TOKENS secret.
"""
import base64
import json
import os
import sys
import time
from pathlib import Path

from garminconnect import Garmin

RUN_TYPES = {"running", "trail_running"}
START_DATE = "2026-11-01"
DATA_FILE = Path("data/runs.json")
TOKEN_OUT = Path(".tokens_refreshed")
PAGE = 50
FIRST_RUN_SCAN = 300   # activities scanned when runs.json is empty
INCREMENTAL_SCAN = 50  # activities scanned on normal runs


def log(msg: str) -> None:
    print(msg, flush=True)


def load_runs() -> list:
    if DATA_FILE.exists():
        text = DATA_FILE.read_text(encoding="utf-8").strip()
        if text:
            return json.loads(text)
    return []


def save_runs(runs: list) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(runs, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(DATA_FILE)


def num(value, digits=1):
    if value is None:
        return None
    try:
        return round(float(value), digits)
    except (TypeError, ValueError):
        return None


def pace_s_per_km(distance_m, duration_s):
    if not distance_m or not duration_s or distance_m <= 0:
        return None
    return round(duration_s / (distance_m / 1000.0), 1)


def build_laps(splits: dict) -> list:
    laps = []
    for i, lap in enumerate((splits or {}).get("lapDTOs") or [], start=1):
        dist = lap.get("distance")
        dur = lap.get("duration")
        laps.append({
            "lap": i,
            "distance_km": num((dist or 0) / 1000.0, 3),
            "duration_s": num(dur, 1),
            "pace_s_per_km": pace_s_per_km(dist, dur),
            "avg_hr": num(lap.get("averageHR"), 0),
            "max_hr": num(lap.get("maxHR"), 0),
            "elevation_gain_m": num(lap.get("elevationGain"), 1),
            "cadence_spm": num(lap.get("averageRunCadence"), 0),
        })
    return laps


def build_run(activity: dict, laps: list) -> dict:
    dist = activity.get("distance")
    dur = activity.get("duration")
    start = (activity.get("startTimeLocal") or "").replace(" ", "T")
    return {
        "id": int(activity["activityId"]),
        "start": start,  # local time, e.g. 2026-12-18T07:30:00
        "type": (activity.get("activityType") or {}).get("typeKey"),
        "distance_km": num((dist or 0) / 1000.0, 3),
        "duration_s": num(dur, 1),
        "avg_pace_s_per_km": pace_s_per_km(dist, dur),
        "avg_hr": num(activity.get("averageHR"), 0),
        "max_hr": num(activity.get("maxHR"), 0),
        "elevation_gain_m": num(activity.get("elevationGain"), 1),
        "cadence_spm": num(activity.get("averageRunningCadenceInStepsPerMinute"), 0),
        "laps": laps,
    }


def fetch_recent_runs(api, max_scan: int) -> list:
    found, start = [], 0

    while start < max_scan:
        page = api.get_activities(start, min(PAGE, max_scan - start))

        if not page:
            break

        for act in page:
            type_key = (act.get("activityType") or {}).get("typeKey")
            activity_date = (act.get("startTimeLocal") or "")[:10]

            if type_key not in RUN_TYPES:
                continue

            if activity_date < START_DATE:
                continue

            found.append(act)

        if len(page) < PAGE:
            break

        start += PAGE

    return found


def main() -> int:
    raw = os.environ.get("GARMIN_TOKENS", "").strip()
    if not raw:
        log("ERROR: GARMIN_TOKENS is not set.")
        return 1
    try:
        token_json = base64.b64decode(raw).decode("utf-8")
        token_before = json.loads(token_json)
    except Exception:  # noqa: BLE001
        log("ERROR: GARMIN_TOKENS is not valid base64 token data. Re-run auth_setup.py.")
        return 1

    api = Garmin()
    try:
        api.login(token_json)
    except Exception as exc:  # noqa: BLE001
        log(f"ERROR: Garmin login with saved tokens failed: {exc}")
        log("Re-run auth_setup.py locally and update the GARMIN_TOKENS secret.")
        return 1

    runs = load_runs()
    known = {r["id"] for r in runs}
    activities = fetch_recent_runs(api, INCREMENTAL_SCAN if known else FIRST_RUN_SCAN)
    new_acts = [a for a in activities if int(a["activityId"]) not in known]
    log(f"Scanned {len(activities)} runs, {len(new_acts)} new.")

    new_runs = []
    for act in new_acts:
        laps = []
        try:
            laps = build_laps(api.get_activity_splits(act["activityId"]))
        except Exception as exc:  # noqa: BLE001
            log(f"WARNING: no splits for {act['activityId']}: {exc}")
        new_runs.append(build_run(act, laps))
        time.sleep(0.5)  # be gentle with Garmin

    if new_runs:
        runs = sorted(runs + new_runs, key=lambda r: r["start"], reverse=True)
        save_runs(runs)
        log(f"Saved {len(new_runs)} new run(s); {len(runs)} total.")

    # Did Garmin rotate the tokens during this run?
    try:
        token_after = json.loads(api.client.dumps())
        if token_after != token_before:
            TOKEN_OUT.write_text(
                base64.b64encode(json.dumps(token_after).encode()).decode("ascii")
            )
            log("Tokens were refreshed; wrote .tokens_refreshed")
    except Exception as exc:  # noqa: BLE001
        log(f"WARNING: could not check token refresh: {exc}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
