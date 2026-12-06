from skills.translations import skill_text
import streamlit as st

from skills.data_analysis.transformations import (
    Transformation,
    transform_value,
    transform_uncertainty,
)


def render_linearisation_uncertainty(block, skill_id):

    key = f"{skill_id}_{block['id']}"

    st.markdown(skill_text("#### Explore transformed uncertainties"))

    st.caption(
        skill_text("Change the measured value, uncertainty "
        "and mathematical transformation.")
    )

    transformations = {
        "Square": Transformation.SQUARE,
        "Square root": Transformation.SQRT,
        "Reciprocal": Transformation.RECIPROCAL,
        "Inverse square": Transformation.INVERSE_SQUARE,
        "Natural logarithm": Transformation.LN,
    }

    formulas = {
        "Square": (
            r"Y=x^2",
            r"\Delta Y\approx2x\Delta x"
        ),
        "Square root": (
            r"Y=\sqrt{x}",
            r"\Delta Y\approx\frac{\Delta x}{2\sqrt{x}}"
        ),
        "Reciprocal": (
            r"Y=\frac{1}{x}",
            r"\Delta Y\approx\frac{\Delta x}{x^2}"
        ),
        "Inverse square": (
            r"Y=\frac{1}{x^2}",
            r"\Delta Y\approx\frac{2\Delta x}{x^3}"
        ),
        "Natural logarithm": (
            r"Y=\ln(x/x_{\mathrm{ref}})",
            r"\Delta Y\approx\frac{\Delta x}{x}"
        ),
    }

    selected = st.selectbox(
        skill_text("Transformation"),
        list(transformations),
        format_func=skill_text, key=f"{key}_transform"
    )

    x = st.slider(
        skill_text("Measured value"),
        min_value=0.5,
        max_value=5.0,
        value=1.5,
        step=0.05,
        key=f"{key}_value"
    )

    dx = st.slider(
        skill_text("Absolute uncertainty"),
        min_value=0.01,
        max_value=0.20,
        value=0.05,
        step=0.01,
        key=f"{key}_uncertainty"
    )

    transformation = transformations[selected]

    y = transform_value(x, transformation)
    dy = transform_uncertainty(
        x, dx, transformation
    )

    st.latex(formulas[selected][0])
    st.latex(formulas[selected][1])

    c1, c2 = st.columns(2)

    with c1:
        st.caption(skill_text("Original measurement"))
        st.latex(
            rf"x={x:.3f}\pm{dx:.3f}"
        )

    with c2:
        st.caption(skill_text("Transformed measurement"))
        st.latex(
            rf"Y={y:.3f}\pm{dy:.3f}"
        )

    st.metric(
        skill_text("Original relative uncertainty"),
        f"{100 * dx / x:.2f}%"
    )

    if selected != "Natural logarithm" and abs(y) > 1e-12:

        st.metric(
            skill_text("Transformed relative uncertainty"),
            f"{100 * dy / abs(y):.2f}%"
        )

    else:
        st.caption(
            skill_text("Relative uncertainty is not used here "
            "for logarithmically transformed values.")
        )

    if dx / x > 0.1:
        st.warning(
            skill_text("The relative uncertainty is large. "
            "First-order propagation may be inaccurate.")
        )

    st.caption(
        skill_text("First-order uncertainty propagation. "
        "For logarithms, the reference value is 1 "
        "in the same units as the measured quantity.")
    )
