# Automated Bug Classification System

A full-stack machine learning application that combines an interactive Streamlit dashboard with a trained ML classifier for real-time bug severity prediction, Kanban workflow management, and analytics.

## System Architecture

The application consists of four integrated modules:

### 📊 Module 1: Operational Dashboard (Phase 1)
Interactive analytics dashboard with real-time filtering and visualization of bug metrics.
- **KPI Metrics**: Total bugs, open backlog, closed/resolved count, average resolution time
- **6 Interactive Charts**:
  - Bugs by Severity Level (bar chart)
  - Backlog Health (donut chart: Open vs. Closed)
  - Monthly Intake vs. Resolution Trend (line chart)
  - Bug Distribution by Module (horizontal bar)
  - Top Modules Stacked by Severity (stacked bar)
  - Resolution Time Distribution (box plot by severity)
- **Flexible Sidebar Filters**: Date range, severity, module, status, environment
- **Data Explorer**: Raw data table with CSV export

### 🧠 Module 2: ML Classifier (Phase 2)
Automated bug severity prediction from title + description text.
- **Trained Model**: Multinomial Naive Bayes + TF-IDF vectorizer
- **Real-World Dataset**: Trained on Eclipse & Mozilla Bugzilla defect records (~7,000 bugs)
- **Prediction Form**: Live classification with confidence probabilities
- **Auto-Ingestion**: Predicted bugs immediately appear on dashboard and Kanban board

### 📋 Module 3: Kanban Board (Phase 2)
Workflow management with status transitions and real-time persistence.
- **4-Column Layout**: Open Backlog → In Progress → Resolved → Closed
- **Bug Cards**: Display ID, title, severity badge, module label
- **Movement Buttons**: Move left/right across columns with instant persistence
- **Severity/Module Filters**: Narrow card visibility for focused work

### 📈 Module 4: Model Performance (Phase 2)
ML model evaluation metrics and academic credibility.
- **Accuracy Metrics**: Test accuracy vs. majority-class baseline
- **Per-Class Metrics**: Precision, Recall, F1-score, Support
- **Confusion Matrix**: Heatmap visualization of classification errors
- **Class Imbalance Discussion**: Addresses well-known Bugzilla severity skew

## Features Summary

- ✅ **Real bug data**: Trained on 7,000+ Eclipse & Mozilla Bugzilla records
- ✅ **ML-powered predictions**: Multinomial Naive Bayes with TF-IDF features
- ✅ **Transparent confidence**: Shows model's probability distribution across all 4 severity classes
- ✅ **Full lifecycle tracking**: Dashboard analytics + Kanban workflow + auto-ingestion
- ✅ **Reproducible data**: ~850 synthetic records for demo/analytics with realistic distributions
- ✅ **Flexible filtering**: All pages support independent, cascading filters
- ✅ **Academic rigor**: Includes dataset citations, baseline comparisons, class imbalance notes

## Installation & Setup

### Prerequisites
- Python 3.10 or higher
- pip package manager

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Key packages**:
- `streamlit` — web application framework
- `pandas` & `numpy` — data handling
- `plotly` — interactive visualizations
- `scikit-learn` — ML model training & inference
- `joblib` — model serialization
- `faker` — synthetic data generation

### 2. Prepare the Datasets

#### Synthetic Data (Operational Dashboard & Kanban)
The app auto-generates `data/bugs.csv` (~850 records) on first launch. To manually regenerate:

```bash
python data_generator.py
```

#### Real-World Data (ML Model Training — already done)
The real dataset `data/real_bug_reports.csv` is already included and pre-trained. 
If you wish to retrain the model:

```bash
python train_classifier.py
```

This will regenerate:
- `models/severity_classifier.joblib` — Multinomial Naive Bayes classifier
- `models/tfidf_vectorizer.joblib` — TF-IDF feature vectorizer
- `models/metrics.json` — Evaluation metrics (accuracy, classification report, confusion matrix)

### 3. Run the Application

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501` with a sidebar menu to navigate between pages:
1. **📊 Operational Dashboard** — Analytics & filtering
2. **🧠 Classify New Bug** — Submit bug with ML prediction
3. **📋 Kanban Board** — Workflow management
4. **📈 ML Model Performance** — Model evaluation metrics

## Retraining the Model

If you wish to retrain the ML classifier with different hyperparameters or a new real-world dataset:

1. **Prepare your dataset** in `data/real_bug_reports.csv` with columns:
   - `Short Description` — bug title/summary
   - `Severity Label` — severity level (blocker, critical, major, normal, minor, trivial)

2. **Run training**:
   ```bash
   python train_classifier.py
   ```

3. **Verify output**:
   - `models/severity_classifier.joblib` — updated model
   - `models/tfidf_vectorizer.joblib` — updated vectorizer
   - `models/metrics.json` — new evaluation metrics

4. **Restart the app** (Streamlit will reload):
   ```bash
   streamlit run app.py
   ```

**Customization**:
Edit `train_classifier.py` to adjust:
- `TfidfVectorizer` parameters (max_features, ngram_range, min_df, max_df)
- Train/test split ratio
- Model type (e.g., LogisticRegression, SVC instead of MultinomialNB)

## Project Structure

```
automated-bug-classification-system/
│
├── data/
│   ├── bugs.csv                      # Synthetic operational dataset (~850 bugs)
│   └── real_bug_reports.csv          # Real Bugzilla dataset (training/eval only)
│
├── models/
│   ├── severity_classifier.joblib    # Trained Multinomial Naive Bayes model
│   ├── tfidf_vectorizer.joblib       # Fitted TF-IDF vectorizer (5000 features)
│   └── metrics.json                  # Evaluation metrics: accuracy, F1, confusion matrix
│
├── data_generator.py                 # Generates synthetic bugs.csv
├── train_classifier.py               # Trains ML model on real_bug_reports.csv
├── predict.py                        # Inference module: predict_severity(), severity_to_priority()
├── utils.py                          # Shared utilities: load_data(), apply_filters(), compute_kpis()
├── charts.py                         # Plotly chart functions (8 functions)
├── kanban.py                         # Kanban board UI & status update logic
├── app.py                            # Main Streamlit app (4-page navigation)
├── requirements.txt                  # Python dependencies
└── README.md                         # This file
```

## Data Model & Severity Mapping

### Operational Data Schema (bugs.csv)
The synthetic operational dataset contains ~850 bug records for dashboard and Kanban workflow:

| Field | Type | Values |
|-------|------|--------|
| `bug_id` | string | BUG-0001, BUG-0002, ... |
| `title` & `description` | string | Free text |
| `severity` | category | Critical, High, Medium, Low |
| `priority` | category | P0, P1, P2, P3 |
| `status` | category | Open, In Progress, Resolved, Closed, Reopened |
| `module` | category | Authentication, Payments, UI/Frontend, API, Database, Reporting, Notifications, Search |
| `bug_type` | category | Functional, UI, Performance, Security, Crash, Data |
| `environment` | category | Production, Staging, Development |
| `reported_date` | date | YYYY-MM-DD (past 12 months) |
| `resolved_date` | date | YYYY-MM-DD or null |
| `reporter` & `assignee` | string | Team member names |

**Derived Fields** (computed at runtime):
- `resolution_time_days` = resolved_date − reported_date (for resolved bugs)
- `month` = reported_date truncated to YYYY-MM (for trends)
- `is_open` = boolean, true if status in [Open, In Progress, Reopened]

### Severity Distribution (Synthetic Data)
- **Critical**: 1–5 days to resolve
- **High**: 3–10 days to resolve
- **Medium**: 5–20 days to resolve
- **Low**: 10–45 days to resolve

Data is skewed toward Medium/Low (realistic for bug trackers); ~70% of bugs are Resolved/Closed.

---

## Machine Learning Model

### Training Data
**Source**: Eclipse & Mozilla Bugzilla defect records ([Lamkanfi et al., 2013](https://github.com/ansymo/msr2013-bug_dataset))

**Dataset Size**: ~7,000 real bug reports from production systems

**Severity Label Mapping** (6 Bugzilla levels → 4 app levels):
| Bugzilla | App Severity |
|----------|--------------|
| blocker, critical | Critical |
| major | High |
| normal | Medium |
| minor, trivial | Low |
| enhancement | (dropped, not a bug) |

### Model Architecture
- **Vectorizer**: TfidfVectorizer (stop_words='english', max_features=5000)
- **Classifier**: Multinomial Naive Bayes
- **Train/Test Split**: 80/20, stratified by class
- **Inference Time**: <1 second per prediction

### Performance Metrics
The trained model is evaluated on the test set (17,736 held-out records). For this task, macro-averaged recall and macro-averaged F1 are the more meaningful primary metrics than raw accuracy because a trivial "always guess Medium" baseline would score 0.813809513069758 accuracy while still failing to detect Critical, High, and Low bugs.

| Metric | Value |
|--------|-------|
| Macro Recall (before balancing) | 0.338 |
| Macro Recall (after balancing) | 0.547 |
| Macro F1 (before balancing) | 0.298 |
| Macro F1 (after balancing) | 0.3728153106390524 |
| Raw Accuracy | 0.4673545331529093 |
| Majority-Class Baseline | 0.813809513069758 (Medium) |

**Per-Class Performance**:
- Critical: precision 0.39435450394354504, recall 0.7052709725315516, f1-score 0.5058572949946751
- High: precision 0.10607187112763321, recall 0.4682713347921225, f1-score 0.17296423519903012
- Medium: precision 0.9208874616844256, recall 0.437092974920327, f1-score 0.5928118393234673
- Low: precision 0.135555055167755, recall 0.5782901056676273, f1-score 0.21962787303903686

### Class Imbalance Caveat
The real Bugzilla dataset exhibits severe class imbalance (well-documented in literature):
- **Medium** dominates at 0.813809513069758 of records
- Critical, High, and Low classes are underrepresented relative to Medium

Before balancing, the model effectively collapsed toward Medium and the Critical-class recall was only about 0.35 (35%). After balancing, Critical recall rose to 0.7052709725315516 (about 71%), and macro recall improved from 0.338 to 0.547. This comes with a tradeoff: raw accuracy is lower than the trivial baseline, but the classifier is now meaningfully detecting minority severity classes instead of ignoring them. See Section 7.2 of the Model Performance page in the app for detailed discussion.

---

## Usage Workflows

### Workflow 1: Analytics & Monitoring
1. Open **Operational Dashboard** (default page)
2. Use sidebar filters (date range, severity, module, status, environment) to explore metrics
3. Expand **Data Explorer** section to view/download filtered bug records as CSV

### Workflow 2: New Bug Classification
1. Navigate to **Classify New Bug** page
2. Enter bug title and description
3. Optionally select module, environment, and bug type
4. Click "Classify and Ingest Bug"
5. View ML prediction (severity + confidence breakdown)
6. Bug is automatically added to bugs.csv with:
   - Predicted severity & derived priority
   - Open status and today's reported_date
   - Assigned reporter & developer

### Workflow 3: Kanban Task Management
1. Navigate to **Kanban Board** page
2. Optionally filter by severity/module
3. View 4 columns: Open Backlog → In Progress → Resolved → Closed
4. Click "Move Left" / "Move Right" buttons on cards to transition status
5. Status changes persist to bugs.csv immediately

### Workflow 4: Model Evaluation
1. Navigate to **ML Model Performance** page
2. View overall accuracy, majority-class baseline, and gap
3. Check per-class precision/recall/F1 metrics
4. Inspect confusion matrix heatmap to identify misclassification patterns
5. Read dataset citation and class imbalance discussion

---

## Bibliography & References

### Dataset
Lamkanfi, A., Pérez, J., & Demeyer, S. (2013). **The Eclipse and Mozilla Defect Tracking Dataset: A Genuine Dataset for Mining Bug Information.** In *Proceedings of the 10th Working Conference on Mining Software Repositories (MSR '13)*. [GitHub Repository](https://github.com/ansymo/msr2013-bug_dataset)

### Relevant Literature
- Tian, Y., Lo, D., & Sun, C. (2013). **DRONE: Predicting Priority of Reported Bugs by Multi-factor Analysis.** In *2013 IEEE International Conference on Software Maintenance*.
- Anvik, J., Hiew, L., & Murphy, G. C. (2006). **Who should fix this bug?** In *Proceedings of the 28th International Conference on Software Engineering*.

---

## Future Scope (Not Currently Implemented)

These features are identified for potential future development:

1. **Duplicate Detection** — Use text embedding similarity (e.g., sentence-BERT) to auto-flag potential duplicates when a new bug is submitted.

2. **Model Explainability** — Add SHAP or LIME to highlight which words in the bug description were most influential in the severity prediction.

3. **Human-in-the-Loop Feedback** — Implement thumbs-up/thumbs-down voting on predictions; periodically retrain model with corrected labels.

4. **Deep Learning Baseline** — Compare Naive Bayes against BERT-based fine-tuning to assess performance trade-offs.

5. **Advanced Analytics** — Metrics like mean-time-to-resolution (MTTR) by module, severity trends over time, team velocity tracking.

6. **Deployment** — Push to Streamlit Cloud or Docker/Kubernetes for production use.

---

## Contact & Support

For questions, bug reports, or feature requests, please open an issue on the project repository.

---

*Last updated: June 2026*
*Phase 1 + Phase 2 complete*
