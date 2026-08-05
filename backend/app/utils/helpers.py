import re
from typing import Optional


def normalize_activity_type(activity_type: str) -> str:
    mapping = {
        "Copy": "Copy",
        "Lookup": "Lookup",
        "SetVariable": "SetVariable",
        "IfCondition": "IfCondition",
        "If Condition": "IfCondition",
    }
    return mapping.get(activity_type, activity_type)


def sanitize_identifier(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", value.strip())
    cleaned = re.sub(r"_+", "_", cleaned)
    if cleaned and cleaned[0].isdigit():
        cleaned = f"var_{cleaned}"
    return cleaned.lower()


def detect_reader_format(source: Optional[str]) -> str:
    if not source:
        return "csv"

    source_lower = source.lower()
    if "csv" in source_lower or "delimited" in source_lower:
        return "csv"
    if "json" in source_lower:
        return "json"
    if "parquet" in source_lower:
        return "parquet"
    if "delta" in source_lower:
        return "delta"
    return "csv"


def detect_writer_format(destination: Optional[str]) -> str:
    if not destination:
        return "delta"

    destination_lower = destination.lower()
    if "delta" in destination_lower:
        return "delta"
    if "parquet" in destination_lower:
        return "parquet"
    if "json" in destination_lower:
        return "json"
    return "delta"


def adf_expression_to_python(expression: Optional[str]) -> str:
    if not expression:
        return "True"

    expr = expression.strip()

    replacements = {
        "@equals(variables('load_flag'),'Y')": "variables.get('load_flag') == 'Y'",
        "@equals(variables('load_flag'), 'Y')": "variables.get('load_flag') == 'Y'",
        "@bool(true)": "True",
        "@bool(false)": "False",
    }

    if expr in replacements:
        return replacements[expr]

    return "True"
