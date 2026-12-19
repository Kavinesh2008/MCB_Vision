from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    Image
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
import tempfile


def generate_report(result, filename):

    # ======================================================
    # CREATE WAVEFORM IMAGE
    # ======================================================

    waveform_file = None

    waveform = result.get("current", result.get("waveform"))
    if waveform is not None:
        image = tempfile.NamedTemporaryFile(prefix="mcb_vision_waveform_", suffix=".png", delete=False)
        waveform_file = image.name
        image.close()
        plt.figure(figsize=(8, 3.5))

        plt.plot(result["time"] * 1000, waveform, color="#e98422", linewidth=1.4)

        if result.get("trip_detected", True):
            plt.axvline(result["trip_time"] * 1000, linestyle="--", label="Trip Event", color="#bd3131")

        plt.xlabel("Time (ms)")
        plt.ylabel("Current (A)")
        plt.title("MCB Short-Circuit Current Waveform")
        plt.grid(True)
        if result.get("trip_detected", True):
            plt.legend()
        plt.tight_layout()
        plt.savefig(waveform_file, dpi=150)
        plt.close()


    # ======================================================
    # DOCUMENT
    # ======================================================

    document = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )


    styles = getSampleStyleSheet()

    title_style = styles["Title"]

    heading_style = styles["Heading2"]

    normal_style = styles["BodyText"]


    story = []


    # ======================================================
    # TITLE
    # ======================================================

    story.append(
        Paragraph(
            "⚡ MCB-VISION",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Automated MCB Test Report",
            heading_style
        )
    )

    story.append(
        Paragraph(
            "Digital Prototype",
            normal_style
        )
    )

    story.append(
        Spacer(1, 20)
    )


    # ======================================================
    # TEST INFORMATION
    # ======================================================

    story.append(
        Paragraph(
            "TEST INFORMATION",
            heading_style
        )
    )


    test_id = result.get(
        "test_id",
        "N/A"
    )


    test_info = [

        ["Test ID", test_id],

        ["MCB Rating",
         f"{result['rating']} A"],

        ["MCB Type",
         result["mcb_type"]],

        ["Poles",
         result.get("poles", "N/A")],

        ["Voltage",
         f"{result['voltage']} V"],

        ["Frequency",
         f"{result['frequency']} Hz"],

        ["Scenario",
         result["scenario"]],

        ["Timestamp",
         result.get("timestamp", "N/A")],

        ["Test-current multiplier",
         f"{result.get('multiplier', 'N/A')} ×"],

        ["Test result", result.get("result", "N/A")]

    ]


    table = Table(
        test_info,
        colWidths=[180, 280]
    )


    table.setStyle(
        TableStyle([

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),

            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.lightgrey
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            )

        ])
    )


    story.append(table)

    story.append(
        Spacer(1, 20)
    )


    # ======================================================
    # ELECTRICAL PARAMETERS
    # ======================================================

    story.append(
        Paragraph(
            "ELECTRICAL PARAMETERS",
            heading_style
        )
    )


    electrical_data = [

        ["Parameter", "Value"],

        [
            "Resistance R",
            f"{result['resistance']:.4f} Ω"
        ],

        [
            "Inductance L",
            f"{result.get('inductance', 0):.5f} H"
        ],

        [
            "Reactance XL",
            f"{result['reactance']:.4f} Ω"
        ],

        [
            "Impedance Z",
            f"{result['impedance']:.4f} Ω"
        ],

        [
            "Power Factor",
            f"{result['power_factor']:.4f}"
        ],

        [
            "Test Current",
            f"{result['test_current']:.2f} A"
        ],

        [
            "RMS Current",
            f"{result['rms_current']:.2f} A"
        ],

        [
            "Peak Current (Ip)",
            f"{result['peak_current']:.2f} A"
        ],

        [
            "Trip Time",
            f"{result['trip_time'] * 1000:.2f} ms"
        ],

        [
            "I²t",
            f"{result['i2t']:.2f} A²s"
        ]

    ]


    table = Table(
        electrical_data,
        colWidths=[250, 210]
    )


    table.setStyle(
        TableStyle([

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.lightgrey
            ),

            (
                "ALIGN",
                (1, 1),
                (-1, -1),
                "RIGHT"
            )

        ])
    )


    story.append(table)

    story.append(
        Spacer(1, 20)
    )


    # ======================================================
    # WAVEFORM
    # ======================================================

    story.append(
        Paragraph(
            "CURRENT WAVEFORM",
            heading_style
        )
    )


    if waveform_file and os.path.exists(waveform_file):

        story.append(
            Image(
                waveform_file,
                width=7 * inch,
                height=3.0 * inch
            )
        )


    story.append(
        Spacer(1, 20)
    )


    # ======================================================
    # IEC WORKFLOW
    # ======================================================

    story.append(
        Paragraph(
            "IEC TEST WORKFLOW",
            heading_style
        )
    )


    iec_data = [
        ["Test Parameter", "Status"]
    ]


    for item in result["iec_results"]:

        iec_data.append([

            item["parameter"],

            item["status"]

        ])


    iec_data.append([

        "Overall Workflow",

        result["iec_overall"]

    ])


    table = Table(
        iec_data,
        colWidths=[300, 160]
    )


    table.setStyle(
        TableStyle([

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.lightgrey
            )

        ])
    )


    story.append(table)

    story.append(
        Spacer(1, 20)
    )


    # ======================================================
    # AI DIAGNOSTICS
    # ======================================================

    story.append(
        Paragraph(
            "AI DIAGNOSTIC ANALYSIS",
            heading_style
        )
    )


    ai_data = [

        ["Prediction",
         result["prediction"]],

        ["Confidence",
         f"{result['confidence']:.2f}%"]

    ]


    probability_data = result.get("probabilities", {})
    if isinstance(probability_data, dict):
        probability_items = probability_data.items()
    else:
        probability_items = zip(result.get("classes", []), probability_data)

    for class_name, probability in probability_items:

        ai_data.append([

            class_name,

            f"{probability * 100:.2f}%"

        ])


    table = Table(
        ai_data,
        colWidths=[250, 210]
    )


    table.setStyle(
        TableStyle([

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),

            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.lightgrey
            )

        ])
    )


    story.append(table)

    story.append(
        Spacer(1, 20)
    )


    # ======================================================
    # FINAL ASSESSMENT
    # ======================================================

    story.append(
        Paragraph(
            "FINAL ASSESSMENT",
            heading_style
        )
    )


    final_data = [

        [
            "IEC Workflow",
            result["iec_overall"]
        ],

        [
            "AI Diagnosis",
            result["prediction"]
        ],

        [
            "AI Confidence",
            f"{result.get('confidence', 0):.2f}%"
        ],

        [
            "Virtual test response",
            result.get("result", "N/A")
        ]

    ]


    table = Table(
        final_data,
        colWidths=[250, 210]
    )


    table.setStyle(
        TableStyle([

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),

            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.lightgrey
            )

        ])
    )


    story.append(table)

    story.append(
        Spacer(1, 30)
    )

    story.append(Paragraph("Prototype limitations", heading_style))
    story.append(Paragraph(
        "All electrical values and events in this report are generated by a software virtual model. "
        "The XGBoost classifier provides screening only and does not control physical equipment. "
        "The engineering workflow is a demonstrator and is not a certified IEC 60898-1 test.",
        normal_style,
    ))
    story.append(Spacer(1, 15))


    # ======================================================
    # DISCLAIMER
    # ======================================================

    story.append(
        Paragraph(
            "This document is generated by the MCB-VISION "
            "digital prototype. It represents a simulated "
            "testing workflow and is not an official IEC "
            "60898-1 certification report.",
            normal_style
        )
    )


    # ======================================================
    # BUILD PDF
    # ======================================================

    document.build(story)


    # ======================================================
    # CLEAN TEMP IMAGE
    # ======================================================

    try:

        if waveform_file:
            os.remove(waveform_file)

    except:

        pass


    return filename
