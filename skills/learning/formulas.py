from html import escape
import streamlit.components.v1 as components


def render_formula(formula):

    safe_formula = escape(formula)

    components.html(f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">

        <link rel="stylesheet"
          href="https://cdn.jsdelivr.net/npm/katex@0.16.22/dist/katex.min.css">

        <script
          src="https://cdn.jsdelivr.net/npm/katex@0.16.22/dist/katex.min.js">
        </script>

        <style>
            body {{
                margin: 0;
                font-family: Arial, sans-serif;
                color: #202420;
            }}

            .formula-card {{
                background: #F0F5E4;
                border-left: 4px solid #729523;
                border-radius: 12px;
                padding: 18px 22px;
                overflow-x: auto;
            }}

            .formula-label {{
                color: #597B21;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1.5px;
            }}

            #formula {{
                font-size: 1.25rem;
                min-width: max-content;
            }}
        </style>
    </head>

    <body>
        <div class="formula-card">
            <div class="formula-label">
                KEY FORMULA
            </div>

            <div id="formula">{safe_formula}</div>
        </div>

        <script>
            const element =
                document.getElementById("formula");

            if (window.katex) {{
                katex.render(
                    element.textContent,
                    element,
                    {{
                        displayMode: true,
                        throwOnError: false
                    }}
                );
            }}
        </script>
    </body>
    </html>
    """, height=145, scrolling=True)
