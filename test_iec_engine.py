from iec_engine import IECTestEngine


engine = IECTestEngine(

    rating=5,

    test_current=50,

    trip_time=0.010,

    i2t=38.15
)


results, overall = engine.evaluate_test()


print()
print("================================")
print("       IEC TEST ENGINE")
print("================================")


for result in results:

    print()

    print(
        result["parameter"]
    )

    print(
        "Status:",
        result["status"]
    )

    print(
        "Value:",
        result["value"]
    )

    print(
        result["message"]
    )


print()
print("--------------------------------")

print(
    "OVERALL RESULT:",
    overall
)

print("================================")