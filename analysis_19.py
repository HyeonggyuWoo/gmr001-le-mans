"""Analysis of official timing observations. No inferred telemetry."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
TRACK_LENGTH_KM = 13.626
PUBLIC_MAX_KMH = 345.0
DRIVERS = {1: "Mathieu Jaminet", 2: "Paul-Loup Chatin", 3: "Daniel Juncadella"}


def load_laps():
    with (ROOT / "data" / "laps_19.json").open(encoding="utf-8") as f:
        df = pd.DataFrame(json.load(f))
    df["driver"] = df["driver_index"].map(DRIVERS)
    df["average_kmh"] = TRACK_LENGTH_KM * 3600 / df["lap_s"]
    median = df["lap_s"].median()
    mad = (df["lap_s"] - median).abs().median()
    # Robust deviation in units of scaled median absolute deviation.
    df["slow_score"] = (df["lap_s"] - median) / max(1.4826 * mad, 0.001)
    df["delta_median_s"] = df["lap_s"] - median
    df["trap_vs_spec_kmh"] = df["trap_kmh"] - PUBLIC_MAX_KMH
    return df.sort_values("lap").reset_index(drop=True)


def load_track():
    with (ROOT / "data" / "sarthe_24h.geojson").open(encoding="utf-8") as f:
        return json.load(f)


def format_lap(seconds):
    if pd.isna(seconds):
        return "—"
    millis = round(float(seconds) * 1000)
    minutes, remainder = divmod(millis, 60000)
    return f"{minutes}:{remainder / 1000:06.3f}"
