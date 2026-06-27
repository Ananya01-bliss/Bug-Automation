import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# Premium severity color palette
SEVERITY_COLORS = {
    "Critical": "#EF4444",  # Red
    "High": "#F97316",      # Orange
    "Medium": "#EAB308",    # Yellow
    "Low": "#10B981"        # Green
}

# General styling configuration for a clean/premium look
CHART_THEME = "plotly_white"

def bugs_by_severity(df):
    """Generates a bar chart of bugs by severity, ordered and color-coded."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Bugs by Severity (No Data)", template=CHART_THEME)
        return fig
        
    # Standardize counts
    severity_counts = (
        df["severity"]
        .value_counts()
        .reindex(["Critical", "High", "Medium", "Low"], fill_value=0)
        .reset_index(name="count")
    )
    
    fig = px.bar(
        severity_counts,
        x="severity",
        y="count",
        color="severity",
        color_discrete_map=SEVERITY_COLORS,
        labels={"severity": "Severity", "count": "Bug Count"},
        title="Bugs by Severity Level"
    )
    
    fig.update_layout(
        template=CHART_THEME,
        showlegend=False,
        hovermode="x unified",
        margin=dict(l=40, r=40, t=50, b=40),
        xaxis_title=None,
        yaxis_title="Count"
    )
    return fig

def bugs_by_module(df):
    """Generates a horizontal bar chart of bugs by module, sorted descending."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Bugs by Module (No Data)", template=CHART_THEME)
        return fig
        
    module_counts = df["module"].value_counts().reset_index(name="count")
    # Sort ascending for Plotly horizontal bar display descending from top
    module_counts = module_counts.sort_values(by="count", ascending=True)
    
    fig = px.bar(
        module_counts,
        x="count",
        y="module",
        orientation="h",
        labels={"module": "Module", "count": "Bug Count"},
        title="Bug Distribution by Module",
        color_discrete_sequence=["#6366F1"]  # Indigo
    )
    
    fig.update_layout(
        template=CHART_THEME,
        margin=dict(l=40, r=40, t=50, b=40),
        xaxis_title="Count",
        yaxis_title=None,
        hovermode="y unified"
    )
    return fig

def monthly_trend(df):
    """Generates a line chart tracking Reported vs Resolved bugs per month."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Monthly Trends (No Data)", template=CHART_THEME)
        return fig
        
    # Group reported bugs by month (YYYY-MM)
    reported_monthly = df.groupby("month").size().reset_index(name="Reported")
    
    # Group resolved bugs by month of resolution
    df_resolved = df[df["resolved_date"].notna()].copy()
    df_resolved["resolved_month"] = df_resolved["resolved_date"].dt.strftime("%Y-%m")
    resolved_monthly = df_resolved.groupby("resolved_month").size().reset_index(name="Resolved")
    resolved_monthly.rename(columns={"resolved_month": "month"}, inplace=True)
    
    # Merge reported and resolved monthly counts
    trend_df = pd.merge(reported_monthly, resolved_monthly, on="month", how="outer").fillna(0)
    trend_df = trend_df.sort_values(by="month")
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=trend_df["month"],
        y=trend_df["Reported"],
        mode="lines+markers",
        name="Bugs Reported",
        line=dict(color="#3B82F6", width=3), # Blue
        marker=dict(size=6)
    ))
    
    fig.add_trace(go.Scatter(
        x=trend_df["month"],
        y=trend_df["Resolved"],
        mode="lines+markers",
        name="Bugs Resolved",
        line=dict(color="#10B981", width=3), # Green
        marker=dict(size=6)
    ))
    
    fig.update_layout(
        template=CHART_THEME,
        title="Monthly Bug Intake vs. Resolution Trend",
        xaxis=dict(type="category", title="Month"),
        yaxis=dict(title="Bug Count"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hovermode="x unified",
        margin=dict(l=40, r=40, t=60, b=40)
    )
    return fig

def open_vs_closed(df):
    """Generates a donut chart of Open vs Closed bugs."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Open vs. Closed Backlog (No Data)", template=CHART_THEME)
        return fig
        
    open_count = df["is_open"].sum()
    closed_count = len(df) - open_count
    
    chart_data = pd.DataFrame({
        "Status Category": ["Open Backlog", "Closed / Resolved"],
        "Count": [open_count, closed_count]
    })
    
    fig = px.pie(
        chart_data,
        names="Status Category",
        values="Count",
        hole=0.5,
        color="Status Category",
        color_discrete_map={
            "Open Backlog": "#F59E0B",      # Amber/Yellow-Orange
            "Closed / Resolved": "#10B981"  # Emerald Green
        },
        title="Backlog Health (Open vs. Closed)"
    )
    
    fig.update_traces(textinfo="percent+value")
    fig.update_layout(
        template=CHART_THEME,
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=-0.1, xanchor="center", x=0.5)
    )
    return fig

def top_components(df):
    """Generates a stacked horizontal bar chart representing top modules cross-tabbed by severity."""
    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Top Components (No Data)", template=CHART_THEME)
        return fig
        
    # Group by module and severity to count
    grouped = df.groupby(["module", "severity"]).size().reset_index(name="count")
    
    # Calculate total counts per module to sort them
    totals = df["module"].value_counts().reset_index(name="total")
    
    # Merge to get ordering
    merged = pd.merge(grouped, totals, on="module")
    # Sort by total count (ascending so that largest appears on top in Plotly horizontal)
    merged = merged.sort_values(by=["total", "severity"], ascending=[True, True])
    
    fig = px.bar(
        merged,
        x="count",
        y="module",
        color="severity",
        orientation="h",
        color_discrete_map=SEVERITY_COLORS,
        category_orders={"severity": ["Critical", "High", "Medium", "Low"]},
        labels={"module": "Module", "count": "Bug Count", "severity": "Severity"},
        title="Top Modules Stacked by Severity"
    )
    
    fig.update_layout(
        template=CHART_THEME,
        margin=dict(l=40, r=40, t=50, b=40),
        xaxis_title="Count of Bugs",
        yaxis_title=None,
        legend_title_text="Severity",
        barmode="stack",
        hovermode="y unified"
    )
    return fig

def resolution_time_box_plot(df):
    """Generates a box plot showing resolution time distribution by severity."""
    # Filter to only include resolved bugs
    resolved_df = df[df["resolved_date"].notna()].copy()
    
    if resolved_df.empty:
        fig = go.Figure()
        fig.update_layout(title="Resolution Time Distribution (No Resolved Data)", template=CHART_THEME)
        return fig
        
    fig = px.box(
        resolved_df,
        x="severity",
        y="resolution_time_days",
        color="severity",
        color_discrete_map=SEVERITY_COLORS,
        category_orders={"severity": ["Critical", "High", "Medium", "Low"]},
        labels={"severity": "Severity", "resolution_time_days": "Days to Resolve"},
        title="Resolution Time Distribution by Severity"
    )
    
    fig.update_layout(
        template=CHART_THEME,
        showlegend=False,
        margin=dict(l=40, r=40, t=50, b=40),
        xaxis_title="Severity Level",
        yaxis_title="Days to Resolve",
        hovermode="closest"
    )
    return fig

def confidence_probs_chart(confidence_dict):
    """Generates a bar chart showing the model's confidence across all severity classes."""
    if not confidence_dict:
        confidence_dict = {"Critical": 0.0, "High": 0.0, "Medium": 0.0, "Low": 0.0}

    ordered_labels = ["Critical", "High", "Medium", "Low"]
    chart_data = []
    for label in ordered_labels:
        probability = confidence_dict.get(label, 0.0)
        chart_data.append({
            "Severity": label,
            "Confidence (%)": float(probability) * 100
        })

    data = pd.DataFrame(chart_data)
    fig = px.bar(
        data,
        x="Severity",
        y="Confidence (%)",
        color="Severity",
        color_discrete_map=SEVERITY_COLORS,
        text="Confidence (%)",
        title="Model Prediction Confidence"
    )
    fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
    fig.update_layout(
        template=CHART_THEME,
        yaxis_range=[0, 110],
        showlegend=False,
        margin=dict(l=40, r=40, t=50, b=40),
        xaxis_title=None,
        yaxis_title="Confidence Percentage"
    )
    return fig

def confusion_matrix_heatmap(cm, labels):
    """Generates a heatmap of the confusion matrix."""
    fig = px.imshow(
        cm,
        labels=dict(x="Predicted Severity", y="Actual Severity", color="Number of Bugs"),
        x=labels,
        y=labels,
        text_auto=True,
        color_continuous_scale="Blues",
        title="Confusion Matrix Heatmap"
    )
    fig.update_layout(
        template=CHART_THEME,
        margin=dict(l=40, r=40, t=50, b=40)
    )
    return fig

