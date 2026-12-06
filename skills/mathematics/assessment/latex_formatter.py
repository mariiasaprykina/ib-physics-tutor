LATEX_LABELS = {
    "m/r": r"\frac{m}{r}",
    "sqrt(m/r)": r"\sqrt{\frac{m}{r}}",
    "m*r": r"mr",
    "r/m": r"\frac{r}{m}",
    "m": r"m",
    "r": r"r",
    "4rhoL/pi": r"\frac{4\rho L}{\pi}",
    "pi/(4rhoL)": r"\frac{\pi}{4\rho L}",
    "rho": r"\rho",
    "4rho/(pi*L)": r"\frac{4\rho}{\pi L}",
    "L": r"L",
    "-lambda": r"-\lambda",
    "lambda": r"\lambda",
    "A0": r"A_0",
    "1/lambda": r"\frac{1}{\lambda}",
    "ln(A0/Aref)": r"\ln\left(\frac{A_0}{A_{\mathrm{ref}}}\right)"
}


def format_math_option(value):

    if value in LATEX_LABELS:
        return f"${LATEX_LABELS[value]}$"

    return value


UNIT_LATEX_LABELS = {
    "m": r"\mathrm{m}",
    "s": r"\mathrm{s}",
    "m/s": r"\mathrm{m\,s^{-1}}",
    "m²/s²": r"\mathrm{m^2\,s^{-2}}",
    "m^2/s^2": r"\mathrm{m^2\,s^{-2}}",
    "N": r"\mathrm{N}",
    "N^0.5": r"\mathrm{N^{1/2}}",
    "kg": r"\mathrm{kg}",
    "m²": r"\mathrm{m^2}",
    "m^2": r"\mathrm{m^2}",
    "m^-2": r"\mathrm{m^{-2}}",
    "ohm": r"\Omega",
    "ohm^-1": r"\Omega^{-1}",
    "ohm m²": r"\Omega\,\mathrm{m^2}",
    "ohm m": r"\Omega\,\mathrm{m}",
    "Bq": r"\mathrm{Bq}",
    "s^-1": r"\mathrm{s^{-1}}",
}


def format_unit_option(value):
    if value in UNIT_LATEX_LABELS:
        return f"${UNIT_LATEX_LABELS[value]}$"

    return value
