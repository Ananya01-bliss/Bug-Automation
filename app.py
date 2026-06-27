import streamlit as st
import pandas as pd
import os
import datetime
import json

# Import local modules
from utils import load_data, apply_filters, compute_kpis
import charts
from predict import predict_severity, severity_to_priority, clean_text
from kanban import render_kanban_page

# Page Configuration
st.set_page_config(
    page_title="Automated Bug Classification System",
    page_icon="🐛",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Shared across pages)
st.markdown("""
<style>
    /* Metric styling */
    [data-testid="stMetricLabel"] > div {
        font-weight: 600;
        font-size: 0.9rem !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    [data-testid="stMetricValue"] > div {
        font-weight: 800;
        font-size: 2.2rem !important;
    }
    /* Severity label styling */
    .severity-badge {
        color: white;
        padding: 4px 10px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 1rem;
        display: inline-block;
        margin-right: 10px;
    }
</style>
""", unsafe_allow_html=True)

DATA_PATH = "data/bugs.csv"

# Check database existence
if not os.path.exists(DATA_PATH):
    st.info("Generating synthetic bug dataset for the first run...")
    from data_generator import generate_bugs_dataset
    generate_bugs_dataset(DATA_PATH)

# Navigation Menu in Sidebar
st.sidebar.image("https://img.icons8.com/color/96/bug.png", width=80)
st.sidebar.title("System Menu")

page = st.sidebar.radio(
    "Go To:",
    [
        "📊 Operational Dashboard",
        "🧠 Classify New Bug",
        "📋 Kanban Board",
        "📈 ML Model Performance"
    ]
)

# --- PAGE 1: OPERATIONAL DASHBOARD ---
if page == "📊 Operational Dashboard":
    st.title("📊 Operational Analytics Dashboard")
    st.markdown("Monitor team velocity, critical hot-spots, and backlog health in real-time.")
    
    # Load dataset
    df = load_data(DATA_PATH)
    
    # Sidebar Filters (Specific to Dashboard, with unique keys to prevent leakage)
    st.sidebar.subheader("Dashboard Filters")
    min_date = df["reported_date"].min().date()
    max_date = df["reported_date"].max().date()
    
    selected_dates = st.sidebar.date_input(
        "Reported Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="dash_dates"
    )
    
    if isinstance(selected_dates, tuple) and len(selected_dates) == 1:
        date_range = (selected_dates[0], selected_dates[0])
    elif isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        date_range = selected_dates
    else:
        date_range = (min_date, max_date)
        
    severities = ["Critical", "High", "Medium", "Low"]
    selected_severities = st.sidebar.multiselect(
        "Severity Level",
        options=severities,
        default=severities,
        key="dash_severity"
    )
    
    modules = sorted(df["module"].unique())
    selected_modules = st.sidebar.multiselect(
        "Affected Module",
        options=modules,
        default=modules,
        key="dash_module"
    )
    
    statuses = ["Open", "In Progress", "Resolved", "Closed", "Reopened"]
    selected_statuses = st.sidebar.multiselect(
        "Bug Status",
        options=statuses,
        default=statuses,
        key="dash_status"
    )
    
    environments = sorted(df["environment"].unique())
    selected_environments = st.sidebar.multiselect(
        "Environment",
        options=environments,
        default=environments,
        key="dash_environment"
    )
    
    # Apply Filters
    filtered_df = apply_filters(
        df=df,
        severity=selected_severities,
        module=selected_modules,
        status=selected_statuses,
        environment=selected_environments,
        date_range=date_range
    )
    
    if filtered_df.empty:
        st.warning("⚠️ No bugs match the selected filters. Please adjust your criteria.")
    else:
        # Compute KPIs
        kpis = compute_kpis(filtered_df)
        
        # Metric Cards Row
        st.markdown("### Key Metrics")
        kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)
        with kpi_col1:
            with st.container(border=True):
                st.metric("Total Bugs", f"{kpis['total_bugs']:,}")
        with kpi_col2:
            with st.container(border=True):
                st.metric("Open Backlog", f"{kpis['open_bugs']:,}")
        with kpi_col3:
            with st.container(border=True):
                st.metric("Closed / Resolved", f"{kpis['closed_bugs']:,}")
        with kpi_col4:
            with st.container(border=True):
                res_time = kpis['avg_resolution_time']
                res_text = f"{res_time:.1f} Days" if res_time is not None else "N/A"
                st.metric("Avg. Resolution Time", res_text)
                
        st.markdown("---")
        
        # Visualizations Grid
        st.markdown("### Visualizations")
        row1_col1, row1_col2 = st.columns(2)
        with row1_col1:
            with st.container(border=True):
                st.plotly_chart(charts.bugs_by_severity(filtered_df), use_container_width=True)
        with row1_col2:
            with st.container(border=True):
                st.plotly_chart(charts.open_vs_closed(filtered_df), use_container_width=True)
                
        row2_col1, row2_col2 = st.columns(2)
        with row2_col1:
            with st.container(border=True):
                st.plotly_chart(charts.monthly_trend(filtered_df), use_container_width=True)
        with row2_col2:
            with st.container(border=True):
                st.plotly_chart(charts.bugs_by_module(filtered_df), use_container_width=True)
                
        row3_col1, row3_col2 = st.columns(2)
        with row3_col1:
            with st.container(border=True):
                st.plotly_chart(charts.top_components(filtered_df), use_container_width=True)
        with row3_col2:
            with st.container(border=True):
                st.plotly_chart(charts.resolution_time_box_plot(filtered_df), use_container_width=True)
                
        st.markdown("---")
        
        # Data Explorer
        st.markdown("### Data Explorer")
        with st.expander("📋 View Filtered Raw Bug Records", expanded=False):
            display_df = filtered_df.copy()
            display_df["reported_date"] = display_df["reported_date"].dt.strftime("%Y-%m-%d")
            display_df["resolved_date"] = display_df["resolved_date"].apply(
                lambda x: x.strftime("%Y-%m-%d") if pd.notnull(x) else ""
            )
            display_df["resolution_time_days"] = display_df["resolution_time_days"].apply(
                lambda x: f"{int(x)} days" if pd.notnull(x) else "Unresolved"
            )
            
            st.dataframe(
                display_df,
                use_container_width=True,
                column_config={
                    "bug_id": st.column_config.TextColumn("Bug ID", width="small"),
                    "title": st.column_config.TextColumn("Bug Title", width="large"),
                    "severity": st.column_config.TextColumn("Severity"),
                    "priority": st.column_config.TextColumn("Priority"),
                    "status": st.column_config.TextColumn("Status"),
                    "module": st.column_config.TextColumn("Module"),
                    "bug_type": st.column_config.TextColumn("Type"),
                    "environment": st.column_config.TextColumn("Environment"),
                    "reported_date": st.column_config.TextColumn("Reported Date"),
                    "resolved_date": st.column_config.TextColumn("Resolved Date"),
                    "resolution_time_days": st.column_config.TextColumn("Resolution Time"),
                    "reporter": st.column_config.TextColumn("Reporter"),
                    "assignee": st.column_config.TextColumn("Assignee")
                }
            )
            
            # Download Button
            csv_data = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Download Filtered Data as CSV",
                data=csv_data,
                file_name=f"filtered_bug_records.csv",
                mime="text/csv",
                use_container_width=True
            )

# --- PAGE 2: CLASSIFY NEW BUG ---
elif page == "🧠 Classify New Bug":
    st.title("🧠 Live Bug Severity Classification")
    st.markdown(
        "Input a new bug report. The system uses a trained Machine Learning model "
        "(Multinomial Naive Bayes) to predict its severity, suggest a priority, "
        "and automatically append the record to the operational database."
    )
    
    # Check if models exist
    model_exists = os.path.exists("models/severity_classifier.joblib")
    if not model_exists:
        st.error(
            "🚨 The severity classifier model has not been trained yet! "
            "Please run `python train_classifier.py` in the terminal first to train the model."
        )
    else:
        # Form Container
        with st.container(border=True):
            st.subheader("New Bug Submission Form")
            
            # Form Inputs
            title_input = st.text_input(
                "Bug Title / Summary", 
                placeholder="e.g., Application crashes with NullPointerException when loading the cart page"
            )
            desc_input = st.text_area(
                "Detailed Description & Steps to Reproduce",
                placeholder="Include error stack traces, browser version, and specific steps taken..."
            )
            
            form_col1, form_col2 = st.columns(2)
            with form_col1:
                module_select = st.selectbox(
                    "Affected Module", 
                    ["Authentication", "Payments", "UI/Frontend", "API", "Database", "Reporting", "Notifications", "Search"]
                )
                env_select = st.selectbox(
                    "Environment", 
                    ["Production", "Staging", "Development"]
                )
                bug_type_select = st.selectbox(
                    "Bug Type",
                    ["Functional", "UI", "Performance", "Security", "Crash", "Data"]
                )
            with form_col2:
                reporter_select = st.selectbox(
                    "Reporter (QA)", 
                    ["Alice Vance", "Bob Smith", "Charlie Brown", "Diana Prince", "Evan Wright", "Fiona Gallagher", "George Costanza"]
                )
                assignee_select = st.selectbox(
                    "Assignee (Developer)", 
                    ["Grace Hopper", "Ken Thompson", "Linus Torvalds", "Ada Lovelace", "Alan Turing", "Margaret Hamilton", "Guido van Rossum", "Dennis Ritchie", "Unassigned"]
                )

            show_debug_text = st.checkbox("Show debug text for prediction", value=False)
            submit_btn = st.button("Classify and Ingest Bug", type="primary", use_container_width=True)
            
        if submit_btn:
            if not title_input.strip() or not desc_input.strip():
                st.error("⚠️ Please fill in both the Bug Title and Detailed Description.")
            else:
                # Classify using the ML Model
                cleaned_debug_text = clean_text(f"{title_input} {desc_input}")
                with st.spinner("Classifying bug text..."):
                    predicted_sev, confidence_dict = predict_severity(
                        title_input,
                        desc_input,
                        debug=show_debug_text
                    )
                    suggested_priority = severity_to_priority(predicted_sev)

                if show_debug_text:
                    st.caption("Debug input sent to the vectorizer")
                    st.code(cleaned_debug_text if cleaned_debug_text else "<empty>")
                    
                # Auto-generate Bug ID
                df_bugs = pd.read_csv(DATA_PATH)
                ids = df_bugs["bug_id"].str.extract(r'BUG-(\d+)').dropna().astype(int)
                next_id = int(ids.max().iloc[0]) + 1 if not ids.empty else 1
                new_bug_id = f"BUG-{next_id:04d}"
                
                # Append to bugs.csv
                new_row = {
                    "bug_id": new_bug_id,
                    "title": title_input.strip(),
                    "description": desc_input.strip(),
                    "severity": predicted_sev,
                    "priority": suggested_priority,
                    "status": "Open",
                    "module": module_select,
                    "bug_type": bug_type_select,
                    "environment": env_select,
                    "reported_date": datetime.date.today().strftime("%Y-%m-%d"),
                    "resolved_date": None,
                    "reporter": reporter_select,
                    "assignee": assignee_select
                }
                
                # Convert dict to df row and concat
                new_row_df = pd.DataFrame([new_row])
                df_bugs = pd.concat([df_bugs, new_row_df], ignore_index=True)
                df_bugs.to_csv(DATA_PATH, index=False)
                
                # Success Feedback UI
                st.toast(f"Bug {new_bug_id} classified as {predicted_sev} and ingested!", icon="🎉")
                st.success(f"🎉 Bug report **{new_bug_id}** has been successfully classified and appended to the database.")
                
                # Metrics / Prediction details
                res_col1, res_col2 = st.columns(2)
                
                with res_col1:
                    with st.container(border=True):
                        st.markdown("### Prediction Results")
                        
                        # Set color code badge
                        sev_badge_colors = {
                            "Critical": "#EF4444",
                            "High": "#F97316",
                            "Medium": "#EAB308",
                            "Low": "#10B981"
                        }
                        color = sev_badge_colors.get(predicted_sev, "#94A3B8")
                        
                        st.markdown(
                            f"<p>Predicted Severity: "
                            f"<span class='severity-badge' style='background-color:{color};'>{predicted_sev}</span></p>",
                            unsafe_allow_html=True
                        )
                        st.markdown(
                            f"<p>Suggested Priority: "
                            f"<span class='severity-badge' style='background-color:#6366F1;'>{suggested_priority}</span></p>",
                            unsafe_allow_html=True
                        )
                        st.info(
                            "💡 Suggested priorities align with model predictions: "
                            "Critical→P0, High→P1, Medium→P2, Low→P3."
                        )
                        
                with res_col2:
                    with st.container(border=True):
                        # Show prediction confidence probabilities bar chart
                        st.plotly_chart(
                            charts.confidence_probs_chart(confidence_dict), 
                            use_container_width=True
                        )

# --- PAGE 3: KANBAN BOARD ---
elif page == "📋 Kanban Board":
    # Sidebar warning that filters are independent
    st.sidebar.caption("💡 Kanban filters are independent of dashboard filters.")
    render_kanban_page()

# --- PAGE 4: MODEL PERFORMANCE ---
elif page == "📈 ML Model Performance":
    st.title("📈 Machine Learning Model Performance")
    st.markdown(
        "Evaluate the classifier's metrics on the real-world dataset. The classifier consists "
        "of a TF-IDF vectorizer (5,000 features) and a Multinomial Naive Bayes model."
    )
    
    metrics_path = "models/metrics.json"
    if not os.path.exists(metrics_path):
        st.error(
            "🚨 Evaluation metrics file not found! "
            "Please run `python train_classifier.py` to evaluate the model and output metrics."
        )
    else:
        with open(metrics_path, "r") as f:
            metrics = json.load(f)
            
        # Overall Summary KPIs
        st.markdown("### Overall Metrics")
        m_col1, m_col2, m_col3, m_col4 = st.columns(4)
        
        with m_col1:
            with st.container(border=True):
                st.metric("Test Set Accuracy", f"{metrics['test_accuracy'] * 100:.2f}%")
        with m_col2:
            with st.container(border=True):
                st.metric("Majority-Class Baseline", f"{metrics['majority_class_baseline'] * 100:.2f}%")
        with m_col3:
            with st.container(border=True):
                st.metric("Baseline Gap", f"{(metrics['test_accuracy'] - metrics['majority_class_baseline']) * 100:+.2f}%")
        with m_col4:
            with st.container(border=True):
                st.metric("Dataset Size", f"{metrics['dataset_size']:,}")
                
        st.info(
            f"ℹ️ **Majority Class Imbalance Discussion**: "
            f"The majority class is **{metrics['majority_class_name']}**, making up "
            f"{metrics['majority_class_baseline'] * 100:.2f}% of the records. "
            f"This is a common, well-documented characteristic in bug tracker repositories (e.g., Bugzilla). "
            f"The trained Naive Bayes classifier achieves {metrics['test_accuracy'] * 100:.2f}% accuracy, "
            f"comfortably outperforming the baseline."
        )
        
        st.markdown("---")
        
        # Details Grid
        perf_col1, perf_col2 = st.columns(2)
        
        with perf_col1:
            with st.container(border=True):
                st.markdown("### Classification Report")
                
                # Format report into table
                rep_dict = metrics["classification_report"]
                classes = ["Critical", "High", "Medium", "Low"]
                
                table_rows = []
                for cls in classes:
                    if cls in rep_dict:
                        table_rows.append({
                            "Class": cls,
                            "Precision": f"{rep_dict[cls]['precision']:.2f}",
                            "Recall": f"{rep_dict[cls]['recall']:.2f}",
                            "F1-Score": f"{rep_dict[cls]['f1-score']:.2f}",
                            "Support": f"{int(rep_dict[cls]['support']):,}"
                        })
                
                # Also extract averages
                for avg in ["macro avg", "weighted avg"]:
                    if avg in rep_dict:
                        table_rows.append({
                            "Class": avg.title(),
                            "Precision": f"{rep_dict[avg]['precision']:.2f}",
                            "Recall": f"{rep_dict[avg]['recall']:.2f}",
                            "F1-Score": f"{rep_dict[avg]['f1-score']:.2f}",
                            "Support": f"{int(rep_dict[avg]['support']):,}"
                        })
                        
                st.table(pd.DataFrame(table_rows))
                
        with perf_col2:
            with st.container(border=True):
                # Render Confusion Matrix Heatmap
                fig_cm = charts.confusion_matrix_heatmap(
                    metrics["confusion_matrix"], 
                    metrics["class_labels"]
                )
                st.plotly_chart(fig_cm, use_container_width=True)
                
        st.markdown("---")
        st.markdown(
            "**Dataset Citation & Credit**:\n\n"
            "Lamkanfi, A., Pérez, J., & Demeyer, S. (2013). *The Eclipse and Mozilla Defect Tracking Dataset: "
            "A Genuine Dataset for Mining Bug Information*. In Proceedings of the 10th Working Conference on "
            "Mining Software Repositories (MSR '13). "
            "Data harvested directly from Bugzilla repository hosts and collapsed from 6 original severity levels "
            "(`blocker`, `critical` -> Critical; `major` -> High; `normal` -> Medium; `minor`, `trivial` -> Low)."
        )
