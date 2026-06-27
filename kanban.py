import streamlit as st
import pandas as pd
import datetime
from utils import load_data, apply_filters

DATA_PATH = "data/bugs.csv"

def update_bug_status(bug_id, new_status):
    """Loads the dataset, updates status and resolved date, and saves back to CSV."""
    df = pd.read_csv(DATA_PATH)
    idx = df[df["bug_id"] == bug_id].index
    if len(idx) > 0:
        df.loc[idx, "status"] = new_status
        # Handle resolution date
        if new_status in ["Resolved", "Closed"]:
            df.loc[idx, "resolved_date"] = datetime.date.today().strftime("%Y-%m-%d")
        else:
            # Set to empty/NaN when moved back out of resolved/closed
            df.loc[idx, "resolved_date"] = None
        df.to_csv(DATA_PATH, index=False)
        return True
    return False

def render_kanban_page():
    st.title("📋 Kanban Bug Board")
    st.markdown("Track and update bug status in real-time. Use buttons to transition bugs across lifecycle stages.")

    # Load data
    df = load_data(DATA_PATH)
    if df.empty:
        st.warning("⚠️ No bugs found in operations dataset. Please generate data first.")
        return

    # Sidebar Page-Specific Filters
    st.sidebar.subheader("Kanban Board Filters")
    
    # 1. Kanban Severity Filter
    severities = ["Critical", "High", "Medium", "Low"]
    selected_severities = st.sidebar.multiselect(
        "Kanban Severity",
        options=severities,
        default=severities,
        key="kanban_severity"
    )

    # 2. Kanban Module Filter
    modules = sorted(df["module"].unique())
    selected_modules = st.sidebar.multiselect(
        "Kanban Module",
        options=modules,
        default=modules,
        key="kanban_module"
    )

    # Apply filters
    filtered_df = apply_filters(
        df=df,
        severity=selected_severities,
        module=selected_modules
    )

    if filtered_df.empty:
        st.warning("⚠️ No bugs match the selected board filters.")
        return

    # Columns configuration
    # We combine 'Open' and 'Reopened' into 'Open Backlog'
    status_columns = {
        "Open Backlog": ["Open", "Reopened"],
        "In Progress": ["In Progress"],
        "Resolved": ["Resolved"],
        "Closed": ["Closed"]
    }

    # Render columns side by side
    st_cols = st.columns(4)
    column_names = list(status_columns.keys())

    # Severity color mapping matching Phase 1
    sev_colors = {
        "Critical": "#EF4444",
        "High": "#F97316",
        "Medium": "#EAB308",
        "Low": "#10B981"
    }

    # Iterate over columns
    for col_idx, col_name in enumerate(column_names):
        allowed_statuses = status_columns[col_name]
        col_df = filtered_df[filtered_df["status"].isin(allowed_statuses)]
        
        with st_cols[col_idx]:
            # Styled Column Header
            st.markdown(f"### {col_name} ({len(col_df)})")
            st.markdown("---")
            
            # Limit cards shown in UI for performance
            max_cards = 20
            display_df = col_df.head(max_cards)
            
            if len(col_df) > max_cards:
                st.caption(f"Showing top {max_cards} bugs. Filter to refine.")
                
            for _, bug in display_df.iterrows():
                bug_id = bug["bug_id"]
                title = bug["title"]
                severity = bug["severity"]
                module = bug["module"]
                
                # Render bug card container
                with st.container(border=True):
                    st.markdown(f"**{bug_id}**")
                    # Truncate title
                    truncated_title = title[:60] + "..." if len(title) > 60 else title
                    st.markdown(f"*{truncated_title}*")
                    
                    # Badges
                    bg_color = sev_colors.get(severity, "#94A3B8")
                    st.markdown(
                        f"<div style='margin-bottom:10px;'>"
                        f"<span style='background-color:{bg_color}; color:white; padding:2px 6px; border-radius:4px; font-size:0.75rem; font-weight:bold; margin-right:5px;'>{severity}</span>"
                        f"<span style='background-color:#E2E8F0; color:#475569; padding:2px 6px; border-radius:4px; font-size:0.75rem; font-weight:bold;'>{module}</span>"
                        f"</div>",
                        unsafe_allow_html=True
                    )
                    
                    # Movement arrows block
                    arrow_col1, arrow_col2 = st.columns(2)
                    
                    with arrow_col1:
                        # Show left arrow if we are not in the first column
                        if col_idx > 0:
                            prev_col_name = column_names[col_idx - 1]
                            # When moving left, we default to the first status in that column
                            prev_status = status_columns[prev_col_name][0]
                            if st.button("◀ Move Left", key=f"left_{bug_id}", use_container_width=True):
                                update_bug_status(bug_id, prev_status)
                                st.toast(f"Moved {bug_id} to {prev_col_name}")
                                st.rerun()
                                
                    with arrow_col2:
                        # Show right arrow if we are not in the last column
                        if col_idx < len(column_names) - 1:
                            next_col_name = column_names[col_idx + 1]
                            next_status = status_columns[next_col_name][0]
                            if st.button("Move Right ▶", key=f"right_{bug_id}", use_container_width=True):
                                update_bug_status(bug_id, next_status)
                                st.toast(f"Moved {bug_id} to {next_col_name}")
                                st.rerun()
