TOPIC_TRANSLATIONS = {
    "A": (
        "Space, time and motion",
        "Priestor, čas a pohyb",
        "Простір, час і рух",
        "Пространство, время и движение"
    ),
    "A.1": (
        "Kinematics",
        "Kinematika",
        "Кінематика",
        "Кинематика"
    ),
    "A.2": (
        "Forces and momentum",
        "Sily a hybnosť",
        "Сили та імпульс",
        "Силы и импульс"
    ),
    "A.3": (
        "Work, energy and power",
        "Práca, energia a výkon",
        "Робота, енергія та потужність",
        "Работа, энергия и мощность"
    ),
    "A.4": (
        "Rigid body mechanics",
        "Mechanika tuhého telesa",
        "Механіка твердого тіла",
        "Механика твёрдого тела"
    ),
    "A.5": (
        "Galilean and special relativity",
        "Galileiho relativita a špeciálna teória relativity",
        "Принцип відносності Галілея та спеціальна теорія відносності",
        "Принцип относительности Галилея и специальная теория относительности"
    ),
    "B": (
        "The particulate nature of matter",
        "Časticová podstata látky",
        "Корпускулярна природа речовини",
        "Корпускулярная природа вещества"
    ),
    "B.1": (
        "Thermal energy transfers",
        "Prenos tepelnej energie",
        "Передача теплової енергії",
        "Передача тепловой энергии"
    ),
    "B.2": (
        "Greenhouse effect",
        "Skleníkový efekt",
        "Парниковий ефект",
        "Парниковый эффект"
    ),
    "B.3": (
        "Gas laws",
        "Plynové zákony",
        "Газові закони",
        "Газовые законы"
    ),
    "B.4": (
        "Thermodynamics",
        "Termodynamika",
        "Термодинаміка",
        "Термодинамика"
    ),
    "B.5": (
        "Current and circuits",
        "Elektrický prúd a elektrické obvody",
        "Електричний струм та електричні кола",
        "Электрический ток и электрические цепи"
    ),
    "C": (
        "Wave behaviour",
        "Vlnové javy",
        "Хвильові явища",
        "Волновые явления"
    ),
    "C.1": (
        "Simple harmonic motion",
        "Jednoduchý harmonický pohyb",
        "Гармонічні коливання",
        "Гармонические колебания"
    ),
    "C.2": (
        "Wave model",
        "Model vlnenia",
        "Хвильова модель",
        "Волновая модель"
    ),
    "C.3": (
        "Wave phenomena",
        "Vlnové javy",
        "Хвильові явища",
        "Волновые явления"
    ),
    "C.4": (
        "Standing waves and resonance",
        "Stojaté vlnenie a rezonancia",
        "Стоячі хвилі та резонанс",
        "Стоячие волны и резонанс"
    ),
    "C.5": (
        "Doppler effect",
        "Dopplerov jav",
        "Ефект Доплера",
        "Эффект Доплера"
    ),
    "D": (
        "Fields",
        "Polia",
        "Поля",
        "Поля"
    ),
    "D.1": (
        "Gravitational fields",
        "Gravitačné polia",
        "Гравітаційні поля",
        "Гравитационные поля"
    ),
    "D.2": (
        "Electric and magnetic fields",
        "Elektrické a magnetické polia",
        "Електричні та магнітні поля",
        "Электрические и магнитные поля"
    ),
    "D.3": (
        "Motion in electromagnetic fields",
        "Pohyb v elektromagnetických poliach",
        "Рух в електромагнітних полях",
        "Движение в электромагнитных полях"
    ),
    "D.4": (
        "Induction",
        "Elektromagnetická indukcia",
        "Електромагнітна індукція",
        "Электромагнитная индукция"
    ),
    "E": (
        "Nuclear and quantum physics",
        "Jadrová a kvantová fyzika",
        "Ядерна та квантова фізика",
        "Ядерная и квантовая физика"
    ),
    "E.1": (
        "Structure of the atom",
        "Štruktúra atómu",
        "Будова атома",
        "Строение атома"
    ),
    "E.2": (
        "Quantum physics",
        "Kvantová fyzika",
        "Квантова фізика",
        "Квантовая физика"
    ),
    "E.3": (
        "Radioactive decay",
        "Rádioaktívny rozpad",
        "Радіоактивний розпад",
        "Радиоактивный распад"
    ),
    "E.4": (
        "Fission",
        "Jadrové štiepenie",
        "Поділ ядер",
        "Деление ядер"
    ),
    "E.5": (
        "Fusion and stars",
        "Jadrová fúzia a hviezdy",
        "Ядерний синтез і зорі",
        "Ядерный синтез и звёзды"
    ),
}


def get_topic_name(code, language=None, fallback=None):
    import streamlit as st
    from skills.translations import load_locale

    code = str(code).strip()

    if code not in TOPIC_TRANSLATIONS:
        return fallback if fallback is not None else code

    if language is None:
        language = st.session_state.get("ui_language", "en")

    dictionary = load_locale(language)

    return dictionary.get(
        f"physics_topic_{code}",
        TOPIC_TRANSLATIONS[code][0]
    )


def get_topic_label(code, language=None):
    return f"{code} — {get_topic_name(code, language)}"
