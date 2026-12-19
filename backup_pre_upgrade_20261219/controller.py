import json
import os


STATE_FILE = os.path.join(
    "digital_twin",
    "state.json"
)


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


    with open(
        STATE_FILE,
        "w"
    ) as file:

        json.dump(
            state,
            file,
            indent=4
        )