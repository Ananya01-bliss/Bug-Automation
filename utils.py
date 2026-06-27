import pandas as pd
import numpy as np

def load_data(path):
    """Loads the bugs dataset, cleans it, and computes derived columns.
    
    Derived columns:
    - resolution_time_days: number of days it took to resolve the bug (NaN if open/unresolved)
    - month: string format YYYY-MM representing the reported month
    - is_open: boolean indicating if status is Open, In Progress, or Reopened
    """
    try:
        df = pd.read_csv(path)
    except FileNotFoundError:
        # Return empty DataFrame with correct columns if file doesn't exist
        return pd.DataFrame(columns=[
            "bug_id", "title", "description", "severity", "priority",
            "status", "module", "bug_type", "environment",
            "reported_date", "resolved_date", "reporter", "assignee"
        ])
        
    # Convert dates to datetime
    df["reported_date"] = pd.to_datetime(df["reported_date"])
    df["resolved_date"] = pd.to_datetime(df["resolved_date"])
    
    # Calculate computed columns
    df["resolution_time_days"] = (df["resolved_date"] - df["reported_date"]).dt.days
    df["month"] = df["reported_date"].dt.strftime("%Y-%m")
    df["is_open"] = df["status"].isin(["Open", "In Progress", "Reopened"])
    
    return df

def apply_filters(df, severity=None, module=None, status=None, environment=None, date_range=None):
    """Applies sidebar filters to the DataFrame.
    
    All inputs are optional lists (or a tuple for date_range). If none or empty, no filtering is done on that column.
    """
    if df.empty:
        return df
        
    filtered_df = df.copy()
    
    # Apply date range filter
    if date_range and len(date_range) == 2:
        start_date, end_date = date_range
        if start_date and end_date:
            # Convert start/end dates to datetime for correct comparison
            start_dt = pd.to_datetime(start_date)
            end_dt = pd.to_datetime(end_date)
            filtered_df = filtered_df[
                (filtered_df["reported_date"] >= start_dt) & 
                (filtered_df["reported_date"] <= end_dt)
            ]
            
    # Apply categorical filters (if list is empty, treat as 'Select All')
    if severity:
        filtered_df = filtered_df[filtered_df["severity"].isin(severity)]
    if module:
        filtered_df = filtered_df[filtered_df["module"].isin(module)]
    if status:
        filtered_df = filtered_df[filtered_df["status"].isin(status)]
    if environment:
        filtered_df = filtered_df[filtered_df["environment"].isin(environment)]
        
    return filtered_df

def compute_kpis(df):
    """Computes key metrics for the KPI summary cards."""
    if df.empty:
        return {
            "total_bugs": 0,
            "open_bugs": 0,
            "closed_bugs": 0,
            "avg_resolution_time": None
        }
        
    total_bugs = len(df)
    open_bugs = df["is_open"].sum()
    closed_bugs = total_bugs - open_bugs
    
    # Average resolution time across resolved bugs
    avg_res = df["resolution_time_days"].mean()
    
    return {
        "total_bugs": total_bugs,
        "open_bugs": open_bugs,
        "closed_bugs": closed_bugs,
        "avg_resolution_time": avg_res if not pd.isna(avg_res) else None
    }
