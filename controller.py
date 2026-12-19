import json
import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
STATE_FILE = PROJECT_ROOT / "digital_twin" / "state.json"


def build_machine_state(config, event=None, events=None, test_id=None):
    """Build the shared Python state consumed by the embedded Digital Twin."""
    event = event or {}
    return {
        "test_id": test_id,
        "system": event.get("system", "READY"),
        "stage": event.get("stage", "SYSTEM READY"),
        "contactor": event.get("contactor", "OFF"),
        "mcb": event.get("mcb", "READY"),
        "current": float(event.get("current", 0.0)),
        "trip_time": config.get("trip_time"),
        "trip_detected": bool(config.get("trip_detected", False)),
        "rating": config.get("rating"),
        "mcb_type": config.get("mcb_type"),
        "poles": config.get("poles"),
        "voltage": config.get("voltage"),
        "frequency": config.get("frequency"),
        "resistance": config.get("resistance"),
        "inductance": config.get("inductance"),
        "events": events or [],
    }


def update_machine_state(
    system,
    contactor,
    mcb,
    current,
    trip_time,
    rating,
    step
):

    state = {

        "system":
            system,

        "contactor":
            contactor,

        "mcb":
            mcb,

        "current":
            current,

        "trip_time":
            trip_time,

        "rating":
            rating,

        "step":
            step

    }


    with open(STATE_FILE, "w", encoding="utf-8") as file:

        json.dump(
            state,
            file,
            indent=4
        )
