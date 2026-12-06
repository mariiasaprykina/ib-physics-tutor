import json
from skills.translations import skill_text
import math
from pathlib import Path
from uuid import uuid4

import streamlit as st
import streamlit.components.v1 as components

from skills.instruments.ruler_lab.validator import (
    validate_observation,
    MODEL_VERSION
)

from skills.progress.explore_repository import (
    save_explore_observation
)


ROOT = Path(__file__).parent
BUILD = ROOT / "frontend"

SKILL_ID = "T1.01"
EXPERIMENT_ID = "LEN-RULER-01"


def build_frontend():

    html = (
        ROOT / "index.html"
    ).read_text(encoding="utf-8")

    resources = {
        "/* RULER_LOCALIZATION_JS */": ROOT / "localization.js",
        "/* PHYSICS_JS */": ROOT / "physics.js",
        "/* INSTRUMENT_JS */": ROOT / "instrument.js",
        "/* PRACTICE_JS */": ROOT / "practice.js",
        "/* PRACTICE_CSS */": ROOT / "practice.css",
        "/* STREAMLIT_BRIDGE_JS */":
            ROOT.parents[1]
            / "components"
            / "streamlit_bridge.js"
    }

    for marker, path in resources.items():

        html = html.replace(
            marker,
            path.read_text(encoding="utf-8")
        )

    investigation = ROOT / "investigation.js"

    if investigation.exists():

        html = html.replace(
            "/* INVESTIGATION_JS */",
            investigation.read_text(
                encoding="utf-8"
            )
        )

    else:

        html = html.replace(
            "/* INVESTIGATION_JS */", ""
        )

        html = html.replace(
            '<section id="parallaxInvestigation" '
            'class="guided-practice"></section>',
            ""
        )

    BUILD.mkdir(exist_ok=True)

    target = BUILD / "index.html"

    if (
        not target.exists()
        or target.read_text(encoding="utf-8") != html
    ):

        target.write_text(
            html, encoding="utf-8"
        )


def compare_results(expected, received):

    if not isinstance(received, dict):

        raise ValueError("Invalid model results")

    for key, value in expected.items():

        if key not in received:

            raise ValueError(
                f"Missing result: {key}"
            )

        actual = received[key]

        if value is None:

            if actual is not None:

                raise ValueError(
                    f"Model mismatch: {key}"
                )

        elif (
            isinstance(actual, bool)
            or not isinstance(actual, (int, float))
            or not math.isclose(
                value,
                actual,
                rel_tol=1e-9,
                abs_tol=1e-8
            )
        ):

            raise ValueError(
                f"Model mismatch: {key}"
            )


def render_ruler_instrument(investigation_id=None):

    build_frontend()

    component = components.declare_component(
        "sciencehub_ruler_lab",
        path=str(BUILD)
    )

    user_id = st.session_state["user_id"]

    context = investigation_id or "free"
    key = f"explore_ruler_{user_id}_{context}"

    if key not in st.session_state:

        st.session_state[key] = {
            "session_id": str(uuid4()),
            "last_request": None,
            "ack": None
        }

    state = st.session_state[key]

    language = st.session_state.get("ui_language", "en")

    if language not in {"en", "sk", "uk", "ru"}:
        language = "en"

    locale_path = ROOT.parents[1] / "locales" / f"{language}.json"

    translations = json.loads(
        locale_path.read_text(encoding="utf-8")
    )

    event = component(
        translations=translations,
        ui_language=st.session_state.get("ui_language", "en"),
        ack=state["ack"],
        key=f"{key}_component",
        default=None
    )

    if not isinstance(event, dict):
        return

    request_id = event.get("request_id")

    if (
        not request_id
        or request_id == state["last_request"]
    ):
        return

    state["last_request"] = request_id

    observation_id = event.get("id")

    try:

        parameters, results = (
            validate_observation(
                event["mode"],
                event["parameters"]
            )
        )

        compare_results(
            results,
            event["results"]
        )

        if investigation_id is not None:
            if event["mode"] != "parallax":
                raise ValueError(
                    "Use parallax mode for this investigation"
                )

        save_explore_observation(
            observation_id=observation_id,
            session_id=state["session_id"],
            skill_id=SKILL_ID,
            experiment_id=EXPERIMENT_ID,
            mode=event["mode"],
            parameters=parameters,
            results=results,
            model_version=MODEL_VERSION,
            investigation_id=investigation_id
        )

        state["ack"] = {
            "id": observation_id,
            "ok": True
        }

    except Exception as exc:

        print(
            "Explore observation error:",
            type(exc).__name__,
            str(exc)
        )

        state["ack"] = {
            "id": observation_id,
            "ok": False,
            "message":
                "Observation could not be saved. "
                "Check the instrument and retry."
        }

    st.rerun()



def render_ruler_lab(guided_only=False):

    from skills.instruments.ruler_lab.notebook import (
        render_notebook
    )

    from skills.instruments.ruler_lab.investigation import (
        render_investigation
    )

    from skills.instruments.ruler_lab.research_analysis import (
        render_research_analysis
    )

    user_id = st.session_state["user_id"]

    guided = (
        st.session_state.pop(
            "research_experiment", None
        ) == EXPERIMENT_ID
    )

    mode_key = f"ruler_lab_mode_{user_id}"

    if guided:
        st.session_state[mode_key] = "Guided investigation"

    if guided_only:
        mode = "Guided investigation"
    else:
        mode = st.radio(
            skill_text('Laboratory mode'),
            ["Free exploration", "Guided investigation"],
            format_func=skill_text,
            horizontal=True,
            key=mode_key
        )

    if mode == "Free exploration":

        st.caption(
            skill_text('Explore the instrument and change its physical parameters freely.')
        )

        render_ruler_instrument()
        render_notebook("T1.01")

        return

    investigation = render_investigation()

    if not investigation:
        return

    investigation_id = investigation["id"]

    st.markdown(skill_text('### Stage 2 — Data collection'))

    if investigation["status"] == "in_progress":

        st.info(
            skill_text("Select Parallax mode. Follow your "
            "research plan and record observations.")
        )

        render_ruler_instrument(
            investigation_id=investigation_id
        )

    else:

        st.caption(skill_text('This investigation is read-only.'))

    render_research_analysis(investigation)

    from skills.inquiry.completion import (
        render_investigation_completion
    )

    render_investigation_completion(
        investigation_id
    )
