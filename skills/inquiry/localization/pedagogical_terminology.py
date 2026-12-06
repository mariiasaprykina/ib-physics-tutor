PEDAGOGICAL_RULES = {

    "sk": """
Use natural Slovak terminology appropriate for
physics education and inquiry-based learning.

Preferred terminology:

- Inquiry: bádanie.
- Guided inquiry: riadené bádanie.
- Independent inquiry: samostatné bádanie.
- Scientific inquiry: vedecké bádanie.
- Experimental investigation: experimentálne skúmanie.
- Research question: výskumná otázka.
- Experimental design: návrh experimentu.
- Experimental procedure: postup experimentu.
- Inquiry skills: bádateľské zručnosti.
- Inquiry-based teaching: bádateľsky orientované vyučovanie.
- Data collection: zber údajov.
- Data processing: spracovanie údajov.

Do not use 'vyšetrovanie' or 'vyšetrovať'
for scientific inquiry or school experiments.

Distinguish between:
- bádanie: educational inquiry;
- skúmanie: investigation of a physical phenomenon;
- výskum: systematic scientific research;
- experiment: experimental activity.

Use appropriate grammatical forms.
""",

    "uk": """
Use natural Ukrainian scientific and educational terminology.

- Inquiry: дослідження.
- Guided inquiry: кероване дослідження.
- Independent inquiry: самостійне дослідження.
- Research question: дослідницьке питання.
- Experimental design: планування експерименту.
- Data processing: опрацювання даних.
- Inquiry skills: дослідницькі навички.

Avoid literal translations and Russian calques.
Use appropriate Ukrainian grammatical forms.
""",

    "ru": """
Use natural Russian scientific and educational terminology.

- Inquiry: исследование.
- Guided inquiry: исследование под руководством.
- Independent inquiry: самостоятельное исследование.
- Research question: исследовательский вопрос.
- Experimental design: планирование эксперимента.
- Data processing: обработка данных.
- Inquiry skills: исследовательские навыки.

Distinguish scientific investigation from
administrative or criminal investigation.
"""
}


def get_pedagogical_instruction(language_code):

    return PEDAGOGICAL_RULES.get(
        language_code,
        ""
    ).strip()
