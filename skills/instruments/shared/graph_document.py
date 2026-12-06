from skills.translations import skill_text

from io import BytesIO

from docx.shared import Cm

from skills.data_analysis.graph_export import (
    restore_graph,
    export_graph_png
)


def insert_graph(doc, serialized, title):

    doc.add_heading(title, level=3)

    if not serialized:

        doc.add_paragraph(skill_text('No saved graph.'))
        return

    try:

        figure = restore_graph(serialized)

        image = export_graph_png(figure)

        doc.add_picture(
            BytesIO(image),
            width=Cm(15.5)
        )

    except Exception:

        doc.add_paragraph(
            skill_text('Graph image could not be exported. The saved numerical data are provided below.')
        )


def render_graph_analysis_document(
    doc,
    analysis,
    data_table
):

    if not analysis:

        doc.add_paragraph(
            skill_text('No current saved graph analysis.')
        )

        return

    doc.add_heading(
        skill_text('Selected transformations'),
        level=3
    )

    data_table(
        doc,
        [skill_text('Axis'), skill_text('Transformation'), skill_text('Symbol'), skill_text('Unit')],
        [
            [
                "X",
                analysis["x_transformation"],
                analysis["x_axis"]["symbol"],
                analysis["x_axis"]["unit"]
            ],
            [
                "Y",
                analysis["y_transformation"],
                analysis["y_axis"]["symbol"],
                analysis["y_axis"]["unit"]
            ]
        ]
    )

    insert_graph(
        doc,
        analysis.get("original_graph"),
        skill_text('Original experimental graph')
    )

    insert_graph(
        doc,
        analysis.get("selected_graph"),
        skill_text('Graph after selected transformations')
    )

    doc.add_heading(
        skill_text('Transformed experimental data'),
        level=3
    )

    x = analysis["x_axis"]["symbol"]
    y = analysis["y_axis"]["symbol"]

    xu = analysis["x_axis"]["unit"]
    yu = analysis["y_axis"]["unit"]

    data_table(
        doc,
        [
            f"{x} ({xu})" if xu else x,
            f"{y} ({yu})" if yu else y,
            skill_text("Uncertainty in {symbol}", symbol=x),
            skill_text("Uncertainty in {symbol}", symbol=y)
        ],
        [
            [
                row["x"],
                row["y"],
                row["dx"],
                row["dy"]
            ]
            for row in analysis["transformed_data"]
        ]
    )

    doc.add_heading(
        skill_text('Displayed gradient lines'),
        level=3
    )

    lines = analysis.get("displayed_lines", [])

    if lines:

        data_table(
            doc,
            [skill_text('Line'), skill_text('Gradient'), skill_text('Intercept')],
            [
                [
                    line["label"],
                    line["gradient"],
                    line["intercept"]
                ]
                for line in lines
            ]
        )

    else:

        doc.add_paragraph(
            skill_text('No gradient lines were displayed.')
        )

    manual = analysis.get("manual_lines")

    if manual:

        doc.add_heading(
            skill_text('Student-constructed gradient lines'),
            level=3
        )

        doc.add_paragraph(
            skill_text('The following lines were constructed manually by the student.')
        )

        data_table(
            doc,
            [skill_text('Line'), skill_text('Gradient'), skill_text('Intercept')],
            [
                [
                    skill_text('Best-fit line'),
                    manual["best"]["gradient"],
                    manual["best"]["intercept"]
                ],
                [
                    skill_text('Maximum gradient'),
                    manual["maximum"]["gradient"],
                    manual["maximum"]["intercept"]
                ],
                [
                    skill_text('Minimum gradient'),
                    manual["minimum"]["gradient"],
                    manual["minimum"]["intercept"]
                ]
            ]
        )

        doc.add_paragraph(
            skill_text("These values represent the student's submitted lines, not independently verified correct results.")
        )

    fit = analysis.get("automatic_regression")

    if fit:

        doc.add_heading(
            skill_text('Automatic regression results'),
            level=3
        )

        doc.add_paragraph(
            skill_text('Calculated automatically by the platform.')
        )

        data_table(
            doc,
            [skill_text('Quantity'), skill_text('Value')],
            [
                [skill_text('Gradient'), fit.get("slope")],
                [skill_text('Intercept'), fit.get("intercept")],
                ["R²", fit.get("r_squared")]
            ]
        )

    bounds = analysis.get(
        "automatic_gradient_uncertainty"
    )

    if bounds:

        doc.add_heading(
            skill_text('Automatic gradient uncertainty'),
            level=3
        )

        doc.add_paragraph(
            skill_text('Calculated automatically by the platform.')
        )

        data_table(
            doc,
            [skill_text('Quantity'), skill_text('Value')],
            [
                [
                    skill_text('Minimum gradient'),
                    bounds["minimum_gradient"]
                ],
                [
                    skill_text('Maximum gradient'),
                    bounds["maximum_gradient"]
                ],
                [
                    skill_text('Gradient uncertainty'),
                    bounds["gradient_uncertainty"]
                ]
            ]
        )

        doc.add_paragraph(
            skill_text('Gradient uncertainty = (maximum gradient - minimum gradient) / 2')
        )

    doc.add_heading(
        skill_text('Student analysis and interpretation'),
        level=3
    )

    fields = [
        (
            "reasoning",
            skill_text('Justification of the transformation')
        ),
        (
            "calculations",
            skill_text('Gradient calculations')
        ),
        (
            "interpretation",
            skill_text('Physical interpretation')
        ),
        (
            "uncertainty_reasoning",
            skill_text('Explanation of gradient uncertainty')
        )
    ]

    for key, title in fields:

        p = doc.add_paragraph()
        p.add_run(title).bold = True

        doc.add_paragraph(
            analysis.get(key) or skill_text("Not completed")
        )
