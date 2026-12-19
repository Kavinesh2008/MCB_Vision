class IECTestEngine:

    def __init__(
        self,
        rating,
        test_current,
        trip_time,
        i2t,
        trip_detected=True,
        simulation_result=None
    ):

        self.rating = rating
        self.test_current = test_current
        self.trip_time = trip_time
        self.i2t = i2t
        self.trip_detected = trip_detected
        self.simulation_result = simulation_result


    def evaluate_test(self):

        results = []


        # ------------------------------------------------
        # RULE 1 — Test current generated
        # ------------------------------------------------

        if self.test_current > 0:

            results.append({
                "parameter": "Test Current",
                "status": "PASS",
                "value": self.test_current,
                "message": "Test current generated"
            })

        else:

            results.append({
                "parameter": "Test Current",
                "status": "FAIL",
                "value": self.test_current,
                "message": "No test current"
            })


        # ------------------------------------------------
        # RULE 2 — Trip detection
        # ------------------------------------------------

        if self.trip_detected and self.trip_time > 0:

            results.append({
                "parameter": "Trip Detection",
                "status": "PASS",
                "value": self.trip_time,
                "message": "Trip event detected"
            })

        else:

            results.append({
                "parameter": "Trip Detection",
                "status": "FAIL",
                "value": self.trip_time,
                "message": "Trip event not detected"
            })

        if self.simulation_result is not None:
            status = "PASS" if self.simulation_result == "PASS" else "WARN" if self.simulation_result == "ABNORMAL" else "FAIL"
            results.append({
                "parameter": "Virtual response assessment",
                "status": status,
                "value": self.simulation_result,
                "message": "Prototype rule result; not an IEC certification decision"
            })


        # ------------------------------------------------
        # RULE 3 — I²t measurement
        # ------------------------------------------------

        if self.i2t > 0:

            results.append({
                "parameter": "I²t",
                "status": "PASS",
                "value": self.i2t,
                "message": "I²t calculated"
            })

        else:

            results.append({
                "parameter": "I²t",
                "status": "FAIL",
                "value": self.i2t,
                "message": "I²t calculation failed"
            })


        # ------------------------------------------------
        # Overall result
        # ------------------------------------------------

        failed = any(
            item["status"] in {"FAIL", "WARN"}
            for item in results
        )


        if failed:

            overall = "FAIL"

        else:

            overall = "PASS"


        return results, overall
