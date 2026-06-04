import numpy as np
import pandas as pd
from typing import Dict, Any, List, Optional


def apply_filters(df: pd.DataFrame, filters: List[Dict[str, Any]]) -> pd.DataFrame:
    result = df.copy()
    for filter_item in filters:
        column = filter_item["column"]
        op = filter_item["op"]
        value = filter_item["value"]
        if op == "after":
            result = result[pd.to_datetime(result[column], errors="coerce") >= pd.to_datetime(value)]
        elif op == "before":
            result = result[pd.to_datetime(result[column], errors="coerce") <= pd.to_datetime(value)]
        elif op == "equals":
            result = result[result[column] == value]
        elif op == "contains":
            result = result[result[column].astype(str).str.contains(str(value), case=False, na=False)]
    return result


def aggregate_data(df: pd.DataFrame, intent: Dict[str, Any]) -> pd.DataFrame:
    metric = intent.get("target_metric")
    group_by = intent.get("group_by")
    chart_type = intent.get("chart_type")
    scatter_fields = intent.get("scatter_fields")
    message = intent.get("message", "").lower()
    if chart_type == "scatter":
        if scatter_fields:
            x_col = scatter_fields.get("x")
            y_col = scatter_fields.get("y")
        else:
            numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
            x_col, y_col = (numeric_cols[0], numeric_cols[1]) if len(numeric_cols) >= 2 else (None, None)
        if x_col and y_col and x_col in df.columns and y_col in df.columns:
            scatter_df = df[[x_col, y_col]].dropna()
            return scatter_df
    if chart_type == "line":
        date_cols = [c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c]) or "date" in c.lower()]
        if date_cols and metric and metric in df.columns:
            date_col = date_cols[0]
            timeline = df.copy()
            timeline[date_col] = pd.to_datetime(timeline[date_col], errors="coerce")
            timeline = timeline.dropna(subset=[date_col, metric])
            if "monthly" in message or "month" in message:
                timeline["period"] = timeline[date_col].dt.to_period('M').dt.to_timestamp()
            elif "daily" in message or "day" in message:
                timeline["period"] = timeline[date_col].dt.to_period('D').dt.to_timestamp()
            elif "weekly" in message or "week" in message:
                timeline["period"] = timeline[date_col].dt.to_period('W').dt.to_timestamp()
            else:
                timeline["period"] = timeline[date_col].dt.to_period('M').dt.to_timestamp()
            grouped = timeline.groupby("period")[metric].sum().reset_index()
            grouped.columns = [date_col, metric]
            return grouped.sort_values(date_col)
    if group_by and metric and group_by in df.columns:
        if chart_type == "bar":
            grouped = df.groupby(group_by, dropna=False)
            if metric.lower() == "count":
                summary = grouped.size().reset_index(name="count")
            else:
                summary = grouped[metric].sum().reset_index()
            return summary.sort_values(by=metric if metric.lower() != "count" else "count", ascending=False)
    if metric and metric in df.columns:
        if metric.lower() == "count":
            return pd.DataFrame([{"count": len(df)}])
        return pd.DataFrame([{metric: df[metric].sum(), f"average_{metric}": df[metric].mean()}])
    return df.head(20)


def detect_trends(df: pd.DataFrame, intent: Dict[str, Any]) -> List[Dict[str, Any]]:
    insights = []
    numeric_cols = [col for col in df.columns if pd.api.types.is_numeric_dtype(df[col])]
    date_cols = [col for col in df.columns if pd.api.types.is_datetime64_any_dtype(df[col]) or "date" in col.lower()]
    if date_cols and numeric_cols:
        date_col = date_cols[0]
        metric = intent.get("target_metric") or numeric_cols[0]
        timeline = df.copy()
        timeline[date_col] = pd.to_datetime(timeline[date_col], errors="coerce")
        timeline = timeline.dropna(subset=[date_col])[ [date_col, metric] ]
        timeline = timeline.sort_values(date_col)
        if len(timeline) > 2:
            regress = np.polyfit(timeline[date_col].astype(np.int64), timeline[metric].astype(float), 1)
            slope = regress[0]
            direction = "upward" if slope > 0 else "downward" if slope < 0 else "stable"
            insights.append({
                "title": "Trend detected",
                "detail": f"The {metric} trend is {direction} over time.",
                "confidence": float(min(abs(slope) / max(timeline[metric].abs().mean(), 1.0), 1.0)),
            })
    return insights


def detect_correlations(df: pd.DataFrame) -> List[Dict[str, Any]]:
    insights = []
    numeric = df.select_dtypes(include=["number"])
    if numeric.shape[1] >= 2:
        corr = numeric.corr().abs().unstack().sort_values(ascending=False)
        corr = corr[corr < 1.0]
        if not corr.empty:
            highest = corr.index[0]
            value = corr.iloc[0]
            insights.append({
                "title": "Potential correlation",
                "detail": f"{highest[0]} and {highest[1]} show a correlation score of {value:.2f}.",
                "confidence": float(value),
            })
    return insights


def detect_anomalies(df: pd.DataFrame, intent: Dict[str, Any]) -> List[Dict[str, Any]]:
    insights = []
    metric = intent.get("target_metric")
    if metric and metric in df.columns and pd.api.types.is_numeric_dtype(df[metric]):
        values = df[metric].dropna()
        if len(values) >= 2:
            mean = values.mean()
            std = values.std() if values.std() > 0 else 1.0
            outliers = values[(values - mean).abs() > 2 * std]
            if not outliers.empty:
                insights.append({
                    "title": "Anomaly detected",
                    "detail": f"{len(outliers)} records for {metric} fall outside the normal range.",
                    "confidence": min(float(outliers.abs().mean() / (mean + 1e-6)), 1.0),
                })
    return insights


def forecast_trend(df: pd.DataFrame, intent: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    date_cols = [col for col in df.columns if pd.api.types.is_datetime64_any_dtype(df[col]) or "date" in col.lower()]
    metric = intent.get("target_metric")
    if date_cols and metric and metric in df.columns:
        date_col = date_cols[0]
        timeline = df.copy()
        timeline[date_col] = pd.to_datetime(timeline[date_col], errors="coerce")
        timeline = timeline.dropna(subset=[date_col, metric])
        timeline = timeline.sort_values(date_col)
        if len(timeline) >= 3:
            x = np.arange(len(timeline))
            y = timeline[metric].astype(float).to_numpy()
            slope, intercept = np.polyfit(x, y, 1)
            next_value = intercept + slope * (len(x) + 1)
            return {
                "title": "Forecast",
                "detail": f"Projected next {metric} value is {next_value:.2f} based on recent trend.",
                "confidence": float(min(abs(slope) / (np.mean(np.abs(y)) + 1e-6), 1.0)),
            }
    return None


def prepare_chart(result: pd.DataFrame, intent: Dict[str, Any]) -> Dict[str, Any]:
    chart_type = intent.get("chart_type", "table")
    if chart_type == "table" or result.empty:
        return None
    labels = []
    datasets = []
    if chart_type in ["line", "bar"] and result.shape[1] >= 2:
        labels = result.iloc[:, 0].astype(str).tolist()
        values = result.iloc[:, 1].astype(float).tolist()
        datasets.append({"label": result.columns[1], "data": values, "backgroundColor": "rgba(37, 99, 235, 0.7)", "borderColor": "rgba(37, 99, 235, 1)", "fill": False})
    elif chart_type == "histogram" and result.shape[1] >= 1:
        labels = result.iloc[:, 0].astype(str).tolist()
        datasets.append({"label": result.columns[0], "data": result.iloc[:, 0].astype(float).tolist(), "backgroundColor": "rgba(16, 185, 129, 0.7)"})
    elif chart_type == "scatter" and result.shape[1] >= 2:
        points_df = result.iloc[:, :2].dropna()
        x_col, y_col = points_df.columns[:2]
        scatter_points = [
            {"x": float(x), "y": float(y)}
            for x, y in zip(points_df.iloc[:, 0], points_df.iloc[:, 1])
            if pd.notna(x) and pd.notna(y)
        ]
        datasets.append({"label": f"{x_col} vs {y_col}", "data": scatter_points, "backgroundColor": "rgba(234, 88, 12, 0.8)"})
        labels = [str(i) for i in points_df.index]
    return {"type": chart_type, "labels": labels, "datasets": datasets}


def build_answer_text(intent: Dict[str, Any], insights: List[Dict[str, Any]], forecast: Optional[Dict[str, Any]]) -> str:
    chart_type = intent.get("chart_type")
    metric = intent.get("target_metric", "your metric")
    group_by = intent.get("group_by")

    if chart_type == "scatter" and intent.get("scatter_fields"):
        x = intent["scatter_fields"]["x"]
        y = intent["scatter_fields"]["y"]
        return f"This scatter chart compares {x} against {y} to reveal how changes in one metric relate to the other."

    if chart_type == "bar" and group_by:
        return f"This bar chart compares {metric} across {group_by} categories, highlighting the strongest and weakest segments."

    if chart_type == "line":
        if "monthly" in intent.get("message", "").lower() or "month" in intent.get("message", "").lower():
            return f"This line chart shows {metric} month over month, revealing trends and seasonality."
        return f"This line chart shows how {metric} evolves over time so you can spot upward or downward trends."

    if chart_type == "histogram":
        return f"This histogram displays the distribution of {metric} values to help identify common ranges and outliers."

    if forecast:
        detail = forecast.get("detail", "a projection")
        return f"Analysis suggests a forecast for {metric}: {detail}. Review the chart and insights for the underlying trend."

    if insights:
        return f"Analysis returns insights for {metric}, including trend and correlation observations based on the current dataset."

    return f"Analysis completed for {metric}. Review the chart and table output for details."


def build_response(df: pd.DataFrame, intent: Dict[str, Any]) -> Dict[str, Any]:
    filtered = apply_filters(df, intent.get("filters", []))
    result = aggregate_data(filtered, intent)
    insights = detect_trends(filtered, intent) + detect_correlations(filtered) + detect_anomalies(filtered, intent)
    forecast = forecast_trend(filtered, intent)
    if forecast:
        insights.append(forecast)
    chart_payload = prepare_chart(result, intent)
    recommendation = None
    if any("anomaly" in insight["title"].lower() for insight in insights):
        recommendation = "Investigate any abnormal spikes or drops in the dataset, especially around filtered segments."
    elif any("trend" in insight["title"].lower() for insight in insights):
        recommendation = "Use the current trend to focus on growth drivers and support stable segments."

    answer_text = build_answer_text(intent, insights, forecast)
    if chart_payload and chart_payload.get("type") != "table":
        answer_text = answer_text.rstrip(".") + "."

    return {
        "answer": answer_text,
        "query": intent.get("message"),
        "chart": chart_payload,
        "table": result.fillna("").to_dict(orient="records") if not result.empty else [],
        "insights": insights,
        "recommendation": recommendation,
        "warnings": ["Using local rule-based NLP; refine your phrasing for best results."],
    }
