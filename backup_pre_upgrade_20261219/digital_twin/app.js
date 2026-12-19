let running = false;

let currentStep = 0;

let timer = null;


const steps =
    document.querySelectorAll(".step");


function setStep(stepNumber) {

    steps.forEach(
        (step, index) => {

            step.classList.remove(
                "active"
            );

            if (index < stepNumber) {

                step.classList.add(
                    "completed"
                );

            }

        }
    );


    if (
        stepNumber >= 0 &&
        stepNumber < steps.length
    ) {

        steps[stepNumber]
            .classList.add("active");

    }

}


function updateMachine(
    system,
    contactor,
    mcb,
    current,
    trip
) {

    document.getElementById(
        "contactorStatus"
    ).innerText =
        contactor;


    document.getElementById(
        "mcbStatus"
    ).innerText =
        mcb;


    document.getElementById(
        "k1Value"
    ).innerText =
        contactor;


    document.getElementById(
        "mcbValue"
    ).innerText =
        mcb;


    document.getElementById(
        "currentValue"
    ).innerText =
        current;


    document.getElementById(
        "tripValue"
    ).innerText =
        trip;


    const contactorElement =
        document.getElementById(
            "contactor"
        );


    const mcbElement =
        document.getElementById(
            "mcb"
        );


    const flowElement =
        document.getElementById(
            "currentFlow"
        );


    contactorElement
        .classList
        .remove("active");


    mcbElement
        .classList
        .remove("tripped");


    flowElement
        .classList
        .remove("active");


    if (
        contactor === "ON"
    ) {

        contactorElement
            .classList
            .add("active");

    }


    if (
        mcb === "TRIPPED"
    ) {

        mcbElement
            .classList
            .add("tripped");

    }


    if (
        current !== "0 A"
    ) {

        flowElement
            .classList
            .add("active");

    }


    flowElement.innerHTML =
        "CURRENT FLOW: <span>"
        +
        current
        +
        "</span>";

}


function startTest() {

    if (running) {

        return;

    }


    running = true;

    currentStep = 0;


    document.getElementById(
        "startButton"
    ).disabled = true;


    const rating =
        document.getElementById(
            "rating"
        ).value;


    document.getElementById(
        "mcbRating"
    ).innerText =
        rating + " A";


    runSequence(
        rating
    );

}


function runSequence(
    rating
) {

    if (
        currentStep >=
        steps.length
    ) {

        finishTest();

        return;

    }


    setStep(
        currentStep
    );


    switch (
        currentStep
    ) {


        // STEP 1

        case 0:

            updateMachine(
                "READY",
                "OFF",
                "READY",
                "0 A",
                "--"
            );

            break;


        // STEP 2

        case 1:

            updateMachine(
                "SAFETY CHECK",
                "OFF",
                "READY",
                "0 A",
                "--"
            );

            break;


        // STEP 3

        case 2:

            updateMachine(
                "CIRCUIT CONFIG",
                "OFF",
                "READY",
                "0 A",
                "--"
            );

            break;


        // STEP 4

        case 3:

            updateMachine(
                "ARMED",
                "ON",
                "ARMED",
                "0 A",
                "--"
            );

            break;


        // STEP 5

        case 4:

            updateMachine(
                "TESTING",
                "ON",
                "TESTING",
                (rating * 10)
                + " A",
                "--"
            );

            break;


        // STEP 6

        case 5:

            updateMachine(
                "DATA ACQUISITION",
                "ON",
                "TESTING",
                (rating * 10)
                + " A",
                "--"
            );

            break;


        // STEP 7

        case 6:

            updateMachine(
                "TRIP DETECTED",
                "ON",
                "TRIPPED",
                "0 A",
                "15 ms"
            );

            break;


        // STEP 8

        case 7:

            updateMachine(
                "SAFE",
                "OFF",
                "TRIPPED",
                "0 A",
                "15 ms"
            );

            break;


        // STEP 9

        case 8:

            updateMachine(
                "ANALYSING",
                "OFF",
                "TRIPPED",
                "0 A",
                "15 ms"
            );

            break;


        // STEP 10

        case 9:

            updateMachine(
                "AI ANALYSIS",
                "OFF",
                "TRIPPED",
                "0 A",
                "15 ms"
            );

            break;

    }


    currentStep++;


    timer =
        setTimeout(
            () => {

                runSequence(
                    rating
                );

            },
            1000
        );

}


function finishTest() {

    running = false;


    document.getElementById(
        "startButton"
    ).disabled = false;


    setStep(
        steps.length
    );


    updateMachine(
        "TEST COMPLETE",
        "OFF",
        "TRIPPED",
        "0 A",
        "15 ms"
    );

}


function resetSystem() {

    clearTimeout(
        timer
    );


    running = false;

    currentStep = 0;


    document.getElementById(
        "startButton"
    ).disabled = false;


    setStep(
        0
    );


    updateMachine(
        "READY",
        "OFF",
        "READY",
        "0 A",
        "--"
    );

}
async function readMachineState() {

    try {

        const response = await fetch(
            "state.json?time=" + Date.now()
        );

        const state =
            await response.json();


        updateMachine(

            state.system,

            state.contactor,

            state.mcb,

            state.current + " A",

            state.trip_time > 0
                ? state.trip_time + " ms"
                : "--"

        );


        document.getElementById(
            "mcbRating"
        ).innerText =
            state.rating + " A";


        if (state.step > 0) {

            setStep(
                state.step - 1
            );

        }

    }

    catch (error) {

        console.log(
            "Waiting for MCB-VISION controller..."
        );

    }

}


setInterval(
    readMachineState,
    500
);


readMachineState();