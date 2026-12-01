
import streamlit as st
import streamlit.components.v1 as components


def show_geogebra(app_name, height=500):
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <script src="https://www.geogebra.org/apps/deployggb.js"></script>
    </head>
    <body style="margin:0; overflow:hidden;">
        <div id="ggb-element"></div>

        <script>
            const params = {{
                appName: "{app_name}",
                width: window.innerWidth,
                height: {height},
                showToolBar: true,
                showMenuBar: false,
                showAlgebraInput: true,
                showResetIcon: true,
                language: "en"
            }};

            const applet = new GGBApplet(params, true);
            applet.inject("ggb-element");
        </script>
    </body>
    </html>
    """

    components.html(html, height=height + 10)


def show_math_tools():

    st.subheader("Math Tools")

    tool = st.radio(
        "Select tool",
        ["Calculator", "GeoGebra"],
        horizontal=True,
        label_visibility="collapsed",
        key="math_tool_selector"
    )

    if tool == "Calculator":
        show_geogebra("scientific", 480)
    else:
        show_geogebra("graphing", 550)
