import re
from datetime import datetime, timedelta
from pandas.api.types import is_datetime64_any_dtype
from typing import Any, Dict, List, Optional

METRIC_KEYWORDS = {
    "revenue": ["revenue", "sales", "income"],
    "units": ["units", "quantity", "volume"],
    "count": ["count", "number", "total orders", "records"],
}

TIME_UNITS = {
    "day": 1,
    "days": 1,
    "month": 30,
    "months": 30,
    "year": 365,
    "years": 365,
}


def find_target_metric(query: str, columns: List[str]) -> str:
    lower = query.lower()
    for metric, aliases in METRIC_KEYWORDS.items():
        for alias in aliases:
            if alias in lower and alias in columns:
                return alias
    for column in columns:
        if any(keyword in column.lower() for keyword in ["revenue", "sales", "amount", "units", "quantity"]):
            return column
    numeric_candidates = [column for column in columns if column.lower() not in ["date", "status", "region", "product", "email"]]
    return numeric_candidates[0] if numeric_candidates else columns[0]


def detect_time_filter(query: str, df_columns: List[str]) -> Optional[Dict[str, Any]]:
    lower = query.lower()
    match = re.search(r"last\s+(\d+)\s*(days|day|months|month|years|year)", lower)
    date_columns = [c for c in df_columns if "date" in c.lower()]
    if match and date_columns:
        quantity = int(match.group(1))
        unit = match.group(2)
        cutoff = datetime.now() - timedelta(days=TIME_UNITS[unit] * quantity)
        return {"column": date_columns[0], "op": "after", "value": cutoff.strftime("%Y-%m-%d")}
    if "last quarter" in lower and date_columns:
        cutoff = datetime.now() - timedelta(days=90)
        return {"column": date_columns[0], "op": "after", "value": cutoff.strftime("%Y-%m-%d")}
    return None


def detect_group_by(query: str, columns: List[str]) -> Optional[str]:
    lower = query.lower()
    match = re.search(r"by\s+([a-z0-9_ ]+)", lower)
    if match:
        candidate = match.group(1).strip()
        for column in columns:
            if column.lower() == candidate or candidate in column.lower():
                return column
    for common in ["region", "product", "status", "category", "month", "week"]:
        if common in lower and any(common in column.lower() for column in columns):
            return next(column for column in columns if common in column.lower())
    return None


def detect_scatter_fields(query: str, columns: List[str]) -> Optional[Dict[str, str]]:
    lower = query.lower()
    if "scatter" in lower or "correlation" in lower or "relationship" in lower or " vs " in lower or " versus " in lower:
        numeric = [c for c in columns if c.lower() not in ["date", "status", "region", "product", "email"]]
        if len(numeric) >= 2:
            parts = re.split(r"\s+vs\s+|\s+versus\s+|\s+and\s+", lower)
            if len(parts) >= 2:
                first = next((c for c in numeric if c.lower() in parts[0]), None)
                second = next((c for c in numeric if c.lower() in parts[1] and c != first), None)
                if first and second:
                    return {"x": first, "y": second}
            return {"x": numeric[0], "y": numeric[1]}
    return None


def detect_chart_type(query: str, group_by: Optional[str], target: str, df_columns: List[str]) -> str:
    lower = query.lower()
    scatter_fields = detect_scatter_fields(query, df_columns)
    if scatter_fields:
        return "scatter"
    if "histogram" in lower or "distribution" in lower or "frequency" in lower:
        return "histogram"
    time_keywords = ["monthly", "trend", "over time", "timeline", "forecast", "progression", "daily", "weekly", "yearly"]
    has_time_keyword = any(keyword in lower for keyword in time_keywords)
    if group_by and group_by.lower() in ["month", "week", "day"]:
        return "line"
    if has_time_keyword and any("date" in c.lower() for c in df_columns):
        return "line"
    if group_by:
        return "bar"
    return "table"


def extract_intent(message: str, df_columns: List[str]) -> Dict[str, Any]:
    intent = {
        "message": message,
        "target_metric": find_target_metric(message, df_columns),
        "group_by": detect_group_by(message, df_columns),
        "filters": [],
        "chart_type": "table",
        "summary": "",
        "scatter_fields": None,
    }
    time_filter = detect_time_filter(message, df_columns)
    if time_filter:
        intent["filters"].append(time_filter)
    intent["scatter_fields"] = detect_scatter_fields(message, df_columns)
    intent["chart_type"] = detect_chart_type(message, intent["group_by"], intent["target_metric"], df_columns)
    return intent


def summarize_intent(intent: Dict[str, Any]) -> str:
    pieces = [f"Analyze {intent['target_metric']}" if intent.get("target_metric") else "Analyze data"]
    if intent.get("group_by"):
        pieces.append(f"grouped by {intent['group_by']}")
    if intent.get("filters"):
        pieces.append("with filters")
    return ", ".join(pieces)
