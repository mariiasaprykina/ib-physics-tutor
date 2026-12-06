import re


SI_UNITS = {
    "мм": "mm",
    "см": "cm",
    "км": "km",
    "мс": "ms",
    "мг": "mg",
    "г": "g",
    "кГц": "kHz",
    "МГц": "MHz",
    "кН": "kN",
    "мА": "mA",
    "мВ": "mV",
    "кВ": "kV",
    "кДж": "kJ",
    "МДж": "MJ",
    "кВт": "kW",
    "МВт": "MW",
    "кПа": "kPa",
    "МПа": "MPa",
    "кг/м³": "kg/m³",
    "Н/м": "N/m",
    "Дж/кг": "J/kg",
    "моль": "mol",
    "м": "m",
    "с": "s",
    "кг": "kg",
    "м/с": "m/s",
    "м/с²": "m/s²",
    "м²": "m²",
    "м³": "m³",
    "с²": "s²",
    "А": "A",
    "В": "V",
    "Н": "N",
    "Дж": "J",
    "Вт": "W",
    "Па": "Pa",
    "Гц": "Hz",
    "Кл": "C",
    "Ом": "Ω",
    "Тл": "T",
    "Бк": "Bq",
    "К": "K"
}


def normalize_si_unit(unit):

    return SI_UNITS.get(unit, unit)


def preserve_si_units(text):

    return re.sub(
        r"\(([^()]*)\)",
        lambda match: (
            "("
            + normalize_si_unit(match.group(1))
            + ")"
        ),
        text
    )
