"""
Unit Converter Skill
====================
Length, weight, and temperature conversions. Standard library only.
"""

import re

MANIFEST = {
    "name": "unit_converter",
    "description": "Convert between units of length, weight, temperature (local, free).",
    "triggers": ["convert", "to celsius", "to fahrenheit", "to kg", "to lbs",
                  "to km", "to miles", "to meters", "to feet"],
}

LENGTH_TO_M = {
    "m": 1, "meter": 1, "meters": 1, "km": 1000, "kilometer": 1000, "kilometers": 1000,
    "mile": 1609.34, "miles": 1609.34, "ft": 0.3048, "feet": 0.3048,
    "foot": 0.3048, "in": 0.0254, "inch": 0.0254, "inches": 0.0254,
    "cm": 0.01, "centimeter": 0.01, "centimeters": 0.01,
}

WEIGHT_TO_KG = {
    "kg": 1, "kilogram": 1, "kilograms": 1, "g": 0.001, "gram": 0.001, "grams": 0.001,
    "lb": 0.453592, "lbs": 0.453592, "pound": 0.453592, "pounds": 0.453592,
    "oz": 0.0283495, "ounce": 0.0283495, "ounces": 0.0283495,
}


def match(text: str) -> bool:
    if re.search(r"[\d.]+\s*(celsius|fahrenheit|c\b|f\b)", text, re.IGNORECASE) and "to" in text:
        return True
    return bool(re.search(
        r"convert\s+[\d.]+\s*\w+\s+to\s+\w+", text, re.IGNORECASE
    )) and not re.search(r"[a-zA-Z]{3}\s+to\s+[a-zA-Z]{3}$", text)  # avoid clashing with currency


def handle(text: str, kernel) -> str:
    # Temperature
    m = re.search(r"([\d.]+)\s*(celsius|fahrenheit|c|f)\s+to\s+(celsius|fahrenheit|c|f)", text, re.IGNORECASE)
    if m:
        value = float(m.group(1))
        from_u = m.group(2).lower()
        to_u = m.group(3).lower()
        return _convert_temp(value, from_u, to_u)

    # Length / weight
    m = re.search(r"convert\s+([\d.]+)\s*(\w+)\s+to\s+(\w+)", text, re.IGNORECASE)
    if m:
        value = float(m.group(1))
        from_u = m.group(2).lower()
        to_u = m.group(3).lower()

        if from_u in LENGTH_TO_M and to_u in LENGTH_TO_M:
            meters = value * LENGTH_TO_M[from_u]
            result = meters / LENGTH_TO_M[to_u]
            return f"{value} {from_u} = {result:.4f} {to_u}"

        if from_u in WEIGHT_TO_KG and to_u in WEIGHT_TO_KG:
            kg = value * WEIGHT_TO_KG[from_u]
            result = kg / WEIGHT_TO_KG[to_u]
            return f"{value} {from_u} = {result:.4f} {to_u}"

    return None


def _convert_temp(value, from_u, to_u):
    from_u = "celsius" if from_u == "c" else "fahrenheit" if from_u == "f" else from_u
    to_u = "celsius" if to_u == "c" else "fahrenheit" if to_u == "f" else to_u

    if from_u == to_u:
        return f"{value} {from_u} = {value} {to_u}"
    if from_u == "celsius" and to_u == "fahrenheit":
        result = value * 9 / 5 + 32
    elif from_u == "fahrenheit" and to_u == "celsius":
        result = (value - 32) * 5 / 9
    else:
        return None
    return f"{value}°{from_u[0].upper()} = {result:.2f}°{to_u[0].upper()}"
