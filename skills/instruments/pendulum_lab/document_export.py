from .document_localization import document_text, document_answer
from .localization import planning_label, evaluation_label

from skills.instruments.shared.graph_document import render_graph_analysis_document

from io import BytesIO

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


COLORS = {
    "black": "171717",
    "lime": "C5F542",
    "green": "E4F6B6",
    "purple": "E6DCFA",
    "blue": "DCECFB",
    "orange": "FFE4C7",
    "pink": "F7DCE8",
    "yellow": "FFF3BD",
    "neutral": "F0F0EE"
}


def shade(cell, color):

    tcPr = cell._tc.get_or_add_tcPr()

    element = OxmlElement("w:shd")

    element.set(qn("w:fill"), color)

    tcPr.append(element)


def create_document(subtitle):

    doc = Document()

    section = doc.sections[0]

    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)

    style = doc.styles["Normal"]

    style.font.name = "Calibri"
    style.font.size = Pt(11)

    table = doc.add_table(rows=1, cols=1)

    cell = table.cell(0, 0)

    shade(cell, COLORS["black"])

    p = cell.paragraphs[0]

    run = p.add_run(
        document_text("SCIENCEHUB / VIRTUAL LAB 01")
    )

    run.bold = True
    run.font.size = Pt(11)
    run.font.color.rgb = RGBColor.from_string(
        COLORS["lime"]
    )

    p = cell.add_paragraph()

    run = p.add_run(
        document_text("Simple Pendulum Investigation")
    )

    run.bold = True
    run.font.size = Pt(24)
    run.font.color.rgb = RGBColor(255, 255, 255)

    p = cell.add_paragraph()

    run = p.add_run(subtitle)

    run.font.color.rgb = RGBColor(220, 220, 220)

    doc.add_paragraph()

    footer = section.footer.paragraphs[0]

    footer.add_run(
        document_text("ScienceHub | Physics | Scientific Inquiry")
    ).font.size = Pt(9)

    return doc


def section_title(doc, title, color="green"):

    table = doc.add_table(rows=1, cols=1)

    cell = table.cell(0, 0)

    shade(cell, COLORS[color])

    p = cell.paragraphs[0]

    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(8)

    run = p.add_run(title)

    run.bold = True
    run.font.size = Pt(15)

    doc.add_paragraph()


def bullets(doc, items):

    for item in items:

        doc.add_paragraph(
            item,
            style="List Bullet"
        )


def answer_space(doc, lines=3):

    for _ in range(lines):

        doc.add_paragraph(
            "_" * 85
        )


def question(doc, text, lines=3):

    p = doc.add_paragraph()

    p.add_run(text).bold = True

    answer_space(doc, lines)


def data_table(doc, headers, rows):

    table = doc.add_table(
        rows=1,
        cols=len(headers)
    )

    table.style = "Table Grid"

    for i, header in enumerate(headers):

        cell = table.rows[0].cells[i]

        cell.text = str(header)

        shade(cell, COLORS["green"])

        for run in cell.paragraphs[0].runs:
            run.bold = True

    for row in rows:

        cells = table.add_row().cells

        for i, value in enumerate(row):

            if isinstance(value, float):

                value = f"{value:.5g}"

            cells[i].text = (
                "" if value is None else str(value)
            )

    doc.add_paragraph()


def to_bytes(doc):

    output = BytesIO()

    doc.save(output)

    return output.getvalue()


def build_blank_protocol():

    doc = create_document(
        document_text("Laboratory Protocol")
    )

    section_title(
        doc, document_text("01 / Research question"), "green"
    )

    doc.add_paragraph(
        document_text("How does the length of a simple pendulum "
        "affect its period of oscillation?")
    )

    question(
        doc,
        document_text("Formulate your hypothesis and justify it."),
        4
    )

    section_title(
        doc, document_text("02 / Experimental variables"), "purple"
    )

    data_table(
        doc,
        [document_text("Variable type"), document_text("Variable"), document_text("Method of control")],
        [
            [document_text("Independent"), "", ""],
            [document_text("Dependent"), "", ""],
            [document_text("Controlled"), "", ""],
            [document_text("Controlled"), "", ""],
            [document_text("Controlled"), "", ""]
        ]
    )

    section_title(
        doc, document_text("03 / Equipment and methodology"), "blue"
    )

    bullets(doc, [
        document_text("Virtual pendulum"),
        document_text("Adjustable string length"),
        document_text("Digital stopwatch"),
        document_text("Oscillation counter"),
        document_text("Experimental notebook")
    ])

    doc.add_paragraph(
        document_text("Suggested lengths: 0.20, 0.40, 0.60, "
        "0.80 and 1.00 m.")
    )

    doc.add_paragraph(
        document_text("Keep the initial angle at 10 degrees, "
        "the mass at 0.10 kg and gravitational "
        "acceleration at 9.81 m/s².")
    )

    steps = [
        document_text("Set the first pendulum length."),
        document_text("Release the pendulum."),
        document_text("Start timing at an identifiable position."),
        document_text("Count ten complete oscillations."),
        document_text("Stop timing at the same phase of motion."),
        document_text("Record the measured time."),
        document_text("Repeat three times for each length."),
        document_text("Repeat for all five lengths.")
    ]

    for step in steps:

        doc.add_paragraph(
            step, style="List Number"
        )

    question(
        doc,
        document_text("Why should the initial angle remain constant?")
    )

    question(
        doc,
        document_text("Why is it preferable to time several oscillations?")
    )

    doc.add_page_break()

    section_title(
        doc, document_text("04 / Raw experimental data"), "orange"
    )

    data_table(
        doc,
        [
            document_text("L (m)"),
            document_text("Trial"),
            document_text("N"),
            document_text("Time (s)"),
            document_text("Timing uncertainty (s)")
        ],
        [
            [length, trial, 10, "", ""]
            for length in [0.20, 0.40, 0.60, 0.80, 1.00]
            for trial in [1, 2, 3]
        ]
    )

    question(
        doc,
        document_text("State the uncertainty of the length measurement."),
        2
    )

    section_title(
        doc, document_text("05 / Data processing"), "yellow"
    )

    doc.add_paragraph(
        document_text("Calculate the period using T = t/N.")
    )

    question(
        doc,
        document_text("Show one example of your calculation.")
    )

    data_table(
        doc,
        [
            document_text("L (m)"),
            document_text("Mean T (s)"),
            document_text("Uncertainty in L (m)"),
            document_text("Uncertainty in T (s)")
        ],
        [
            [length, "", "", ""]
            for length in [0.20, 0.40, 0.60, 0.80, 1.00]
        ]
    )

    question(
        doc,
        document_text("Explain how you estimated the period uncertainty.")
    )

    doc.add_page_break()

    section_title(
        doc, document_text("06 / Graphs and linearization"), "blue"
    )

    bullets(doc, [
        document_text("Plot the original experimental data."),
        document_text("Select and justify a suitable transformation."),
        document_text("Label both axes and include units."),
        document_text("Include measurement uncertainty bars."),
        document_text("Construct a line of best fit."),
        document_text("Determine the gradient."),
        document_text("Estimate the gradient uncertainty."),
        document_text("Interpret the physical meaning of the gradient.")
    ])

    question(
        doc,
        document_text("Which transformation did you choose and why?")
    )

    doc.add_paragraph(
        document_text("Insert your experimental graph below.")
    )

    answer_space(doc, 12)

    question(
        doc,
        document_text("Calculate the gradient and its uncertainty."),
        5
    )

    question(
        doc,
        document_text("What physical quantity can be determined "
        "from the gradient?"),
        4
    )

    doc.add_page_break()

    section_title(
        doc, document_text("07 / Conclusion and evaluation"), "pink"
    )

    questions = [
        document_text("What relationship did you observe?"),
        document_text("Do your results support your hypothesis?"),
        document_text("What is the physical meaning of your results?"),
        document_text("How reliable are your measurements?"),
        document_text("How do your results compare with the theoretical model?"),
        document_text("What are the main limitations of your investigation?"),
        document_text("Suggest specific improvements and justify them."),
        document_text("Write an evidence-based conclusion.")
    ]

    for item in questions:

        question(doc, item, 4)

    return to_bytes(doc)


def build_completed_report(report):

    doc = create_document(
        document_text("Experimental Research Report")
    )

    section_title(
        doc, document_text("01 / Research planning"), "purple"
    )

    planning_fields = [
        "research_question",
        "hypothesis",
        "independent_variable",
        "dependent_variable",
        "controlled_variables",
        "methodology",
        "uncertainties"
    ]

    for key in planning_fields:

        doc.add_heading(
            planning_label(key),
            level=3
        )

        doc.add_paragraph(
            document_answer(report["planning"].get(key))
        )

    section_title(
        doc, document_text("02 / Raw experimental data"), "orange"
    )

    measurements = report["raw_measurements"]

    if measurements:

        data_table(
            doc,
            [document_text("L (m)"), document_text("Angle (°)"), document_text("N"), document_text("t (s)"), document_text("T (s)")],
            [
                [
                    m["length"],
                    m["initial_angle"],
                    m["oscillations"],
                    m["measured_time"],
                    m["period"]
                ]
                for m in measurements
            ]
        )

        data_table(
            doc,
            [document_text("Mass (kg)"), document_text("g (m/s²)"), document_text("dL (m)"), document_text("dt (s)"), document_text("dT (s)")],
            [
                [
                    m["mass"],
                    m["gravity"],
                    m["length_uncertainty"],
                    m["time_uncertainty"],
                    m["period_uncertainty"]
                ]
                for m in measurements
            ]
        )

    else:

        doc.add_paragraph(document_text("No recorded measurements."))

    section_title(
        doc, document_text("03 / Processed data"), "yellow"
    )

    if report["processing_error"]:

        doc.add_paragraph(
            report["processing_error"]
        )

    if report["processed_data"]:

        data_table(
            doc,
            [document_text("L (m)"), document_text("Mean T (s)"), document_text("dL (m)"), document_text("dT (s)")],
            [
                [
                    m["x"],
                    m["y"],
                    m["dx"],
                    m["dy"]
                ]
                for m in report["processed_data"]
            ]
        )

    else:

        doc.add_paragraph(document_text("No processed data."))

    section_title(
        doc, document_text("04 / Graphs and linearization"), "blue"
    )

    if report.get("graph_analysis_status") == "outdated":

        doc.add_paragraph(
            document_text("The experimental data have changed. "
            "The previous analysis is outdated "
            "and has not been included.")
        )

    render_graph_analysis_document(
        doc,
        report.get("graph_analysis"),
        data_table
    )

    section_title(
        doc, document_text("05 / Conclusion and evaluation"), "pink"
    )

    evaluation_fields = [
        "relationship",
        "hypothesis",
        "physical_interpretation",
        "uncertainty",
        "reference_comparison",
        "limitations",
        "improvements",
        "conclusion"
    ]

    for key in evaluation_fields:

        doc.add_heading(
            evaluation_label(key),
            level=3
        )

        doc.add_paragraph(
            document_answer(report["evaluation"].get(key))
        )

    return to_bytes(doc)
