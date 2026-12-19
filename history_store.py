"""Append-only result history that leaves the legacy CSV untouched."""

import csv
import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4


ROOT = Path(__file__).resolve().parent
LEGACY_HISTORY = ROOT / "data" / "test_history.csv"
HISTORY_FILE = ROOT / "data" / "test_history_v2.csv"

FIELDS = [
    "Test ID", "Timestamp", "Rating", "MCB Type", "Poles", "Voltage",
    "Frequency", "Scenario", "Test Current", "RMS Current", "Peak Current",
    "Trip Time (s)", "I2t", "Power Factor", "IEC Result", "AI Prediction",
    "AI Confidence (%)", "AI Probabilities", "Test Result",
]


def _first(row, *keys, default=""):
    for key in keys:
        value = row.get(key)
        if value not in (None, ""):
            return value
    return default


def _normalize_legacy(row):
    """Read both historical header layouts found in the original CSV."""
    if row.get("Test ID") or row.get("test_id"):
        source = row
    elif row.get("AI Confidence") or row.get("ai_prediction"):
        source = {
            "Test ID": row.get("test_id"), "Timestamp": row.get("date_time"),
            "Rating": row.get("rating"), "MCB Type": row.get("mcb_type"),
            "Poles": row.get("poles"), "Voltage": row.get("voltage"),
            "Frequency": row.get("frequency"), "Scenario": row.get("scenario"),
            "Test Current": row.get("test_current"), "RMS Current": row.get("rms_current"),
            "Peak Current": row.get("peak_current"), "Trip Time (s)": _seconds(row.get("trip_time_ms")),
            "I2t": row.get("i2t"), "Power Factor": row.get("power_factor"),
            "IEC Result": row.get("iec_result"), "AI Prediction": row.get("ai_prediction"),
            "AI Confidence (%)": row.get("ai_confidence"), "Test Result": row.get("iec_result"),
        }
    else:
        return None

    test_id = _first(source, "Test ID", "test_id")
    if not test_id:
        return None
    return {
        "Test ID": test_id,
        "Timestamp": _first(source, "Timestamp", "date_time", "date", default=""),
        "Rating": _first(source, "Rating", "rating"),
        "MCB Type": _first(source, "MCB Type", "mcb_type"),
        "Poles": _first(source, "Poles", "poles"),
        "Voltage": _first(source, "Voltage", "voltage"),
        "Frequency": _first(source, "Frequency", "frequency"),
        "Scenario": _first(source, "Scenario", "scenario"),
        "Test Current": _first(source, "Test Current", "test_current"),
        "RMS Current": _first(source, "RMS Current", "rms_current"),
        "Peak Current": _first(source, "Peak Current", "peak_current"),
        "Trip Time (s)": _first(source, "Trip Time (s)", default=_seconds(source.get("Trip Time"))),
        "I2t": _first(source, "I2t", "I2t (A2s)", "i2t"),
        "Power Factor": _first(source, "Power Factor", "power_factor"),
        "IEC Result": _first(source, "IEC Result", "iec_result"),
        "AI Prediction": _first(source, "AI Result", "AI Prediction", "ai_prediction"),
        "AI Confidence (%)": _first(source, "AI Confidence", "AI Confidence (%)", "ai_confidence"),
        "AI Probabilities": "{}",
        "Test Result": _first(source, "IEC Result", "iec_result", "AI Result", default="UNKNOWN"),
    }


def _seconds(value):
    try:
        return float(value) / 1000
    except (TypeError, ValueError):
        return ""


def load_history():
    records = []
    if LEGACY_HISTORY.exists():
        with LEGACY_HISTORY.open("r", newline="", encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                normalized = _normalize_legacy(row)
                if normalized:
                    records.append(normalized)
    if HISTORY_FILE.exists():
        with HISTORY_FILE.open("r", newline="", encoding="utf-8-sig") as stream:
            records.extend(dict(row) for row in csv.DictReader(stream))
    return records


def append_history(result):
    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    is_new = not HISTORY_FILE.exists() or HISTORY_FILE.stat().st_size == 0
    record = {
        "Test ID": result.get("test_id") or f"MCB-{datetime.now():%Y%m%d%H%M%S}-{uuid4().hex[:6].upper()}",
        "Timestamp": result.get("timestamp") or datetime.now().astimezone().isoformat(timespec="seconds"),
        "Rating": result["rating"], "MCB Type": result["mcb_type"], "Poles": result["poles"],
        "Voltage": result["voltage"], "Frequency": result["frequency"], "Scenario": result["scenario"],
        "Test Current": result["test_current"], "RMS Current": result["rms_current"],
        "Peak Current": result["peak_current"], "Trip Time (s)": result.get("trip_time", ""),
        "I2t": result["i2t"], "Power Factor": result["power_factor"],
        "IEC Result": result["iec_overall"], "AI Prediction": result.get("prediction", "UNAVAILABLE"),
        "AI Confidence (%)": result.get("confidence", ""),
        "AI Probabilities": json.dumps(result.get("probabilities", {}), sort_keys=True),
        "Test Result": result["result"],
    }
    with HISTORY_FILE.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(record)
    return record
