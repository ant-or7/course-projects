# Student Expense Tracker

A Tkinter desktop application that extends a mid-term Python expense tracker with data cleaning, exploratory analysis, overspending prediction, and spending-type clustering.

**Course:** CSC 4162: Programming in Python (Fall 2026–27, Section C) — American International University-Bangladesh (AIUB)  
**Instructor:** Md. Kamrul Islam  
**Submission Date:** 19/12/2026

## Team

| # | Name | Student ID |
|---|------|------------|
| 1 | Md. Atik Hasan Antor | 25-62318-2 |
| 2 | Humayra Anjum Sinthia | 25-63577-3 |
| 3 | Fahmid Hossain Farhad | 25-63645-3 |
| 4 | Quazi Mohammad Ehsan | 25-63711-3 |

## Project Overview

The mid-term tracker stores expenses in JSON and computes basic NumPy summaries, which only shows what a student already spent. Student Expense Tracker adds a data science pipeline to answer five questions:

1. Which spending categories take the largest share of a student's budget?
2. How many students overspend (`monthly spending > income + financial aid`), and is it linked to major, year, gender, or payment method?
3. Can income and financial aid predict overspending before the month starts?
4. Do students fall into distinct spending types?
5. How does spending in the app log vary by month, weekday, and member?

## Datasets

| Dataset | Source | Size | Purpose |
|---------|--------|------|---------|
| `data/raw/student_spending.csv` | Kaggle (`sumanthnimmagadda/student-spending-dataset`) | 1,000 rows × 18 columns (USD) | EDA, overspending classifiers, K-Means clustering |
| `data/raw/Group_members_expenses.csv` | Simulated app log (`1 Sep – 30 Nov 2026`, seed 42) | 1,375 rows × 6 columns (BDT) | Data cleaning, time-based EDA, testing app features |

`data_prep.py` cleans both datasets and writes `data/processed/student_spending_clean.csv` (1,000 × 32 after feature engineering) and `data/processed/Group_members_expenses_clean.csv` (1,289 rows after parsing text amounts, normalizing 15 category spellings into 5, unifying date formats, and removing missing amounts, duplicates, invalid values, and typo outliers).

To compare USD survey data with BDT app logs, the nine monthly Kaggle spending columns map to the app's five categories (`Food`, `Transport`, `Bills`, `Education`, `Other`) as percentage shares. Semester tuition ($3,003–$6,000) is excluded from monthly spending.

## Models and Key Results

### Overspending Early Warning (Supervised)

Models use only inputs known at the start of the month (`monthly_income`, `financial_aid`, `age`, `gender`, `year_in_school`, `major`, `preferred_payment_method`), excluding spending columns to prevent data leakage. Evaluated on an 80/20 stratified split (800 train / 200 test) with 5-fold `GridSearchCV` (seed 42):

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC | 5-Fold CV Acc. |
|-------|----------|-----------|--------|----|---------|----------------|
| Baseline (Majority Class) | 0.705 | 0.705 | 1.000 | 0.827 | 0.500 | — |
| Logistic Regression | 0.885 | 0.899 | 0.943 | 0.920 | 0.951 | 0.860 |
| Decision Tree (`max_depth=4`, `min_samples_leaf=20`) | 0.880 | 0.921 | 0.908 | 0.914 | 0.942 | 0.860 |
| KNN (`k=21`, uniform weights) | 0.860 | 0.874 | 0.936 | 0.904 | 0.936 | 0.853 |

- **Main finding:** 70.5% of students in the dataset overspend (by ~$510/month on average). Overspending shows no statistically significant link to major (`p = 0.99`), year (`p = 0.54`), gender (`p = 0.24`), or payment method (`p = 0.52`). Instead, it depends on whether `income + aid` covers the ~$1,800 median monthly spending.

### Spending Types (K-Means Clustering)

Using standardized category shares with `k = 3` (silhouette score `0.191`), students group into three overlapping tendencies:
- **Rent-Heavy (412 students):** 45% Bills share, 76% overspend rate.
- **Lifestyle & Commuter (260 students):** Higher Other and Transport shares, lowest average spending ($1,690).
- **Study-Focused & Foodie (328 students):** Higher Education and Food shares.

## App Features

The existing mid-term features (add, search, update, delete, and summary via `tracker.py` and `expenses.json`) remain unchanged. Options 8–14 in `insights.py` add data-driven views to the Tkinter GUI:

- **Monthly Report:** Month × category pivot table, daily average, largest expense, and busiest weekday.
- **Spending Charts:** Category pie chart, daily bar chart with cumulative trend, and weekday totals saved as PNGs.
- **Budget Forecast:** Fits a linear trend (`numpy.polyfit`) to cumulative spending to project month-end totals and suggest a safe daily limit.
- **Compare with Students:** Compares the user's category shares against the Kaggle average and assigns a K-Means spending type.
- **Overspending Risk Check:** Takes monthly income, financial aid, and profile details in USD and reports `LOW` / `MEDIUM` / `HIGH` risk using the three trained classifiers.
- **Import / Export CSV:** Imports raw CSV logs using `data_prep.clean_app_data` (skipping duplicate IDs) and exports records via Pandas.

## Repository Structure

```text
Student Expense Tracker/
├── data/
│   ├── raw/
│   │   ├── Group_members_expenses.csv
│   │   └── student_spending.csv
│   └── processed/
│       ├── Group_members_expenses_clean.csv
│       └── student_spending_clean.csv
├── submission/           # Final submission package and project report PDF
├── data_prep.py          # Shared cleaning and feature engineering functions
├── train_models.py       # Trains classifiers and K-Means; saves models/*.joblib
├── insights.py           # Analytics, forecasting, charts, and model inference
├── tracker.py            # Core Expense and ExpenseManager classes (JSON storage)
├── main.py               # Tkinter GUI entry point
├── expenses.json         # Local expense records
└── Final_Analysis.ipynb  # Full EDA, statistical tests, and model evaluation notebook
```

## Setup and Running

Install the required Python packages (`numpy`, `pandas`, `matplotlib`, `scikit-learn`, `joblib`; `tkinter` is included with standard Python):

```bash
pip install numpy pandas matplotlib scikit-learn joblib
```

Run the pipeline in order from the project root (random seeds are fixed at `42`):

```bash
python data_prep.py
python train_models.py
python main.py
```

`train_models.py` creates the `models/` directory and saves the `.joblib` model files required by the app's risk check and student comparison features. Open `Final_Analysis.ipynb` in Jupyter to view or re-run the full exploratory analysis and plots.

## Limitations

- The Kaggle dataset appears synthetic (uniform income/aid ranges and near-zero correlations between spending and income), which contributes to the low K-Means silhouette score (`0.191`).
- The Kaggle survey reflects US costs in USD, whereas the app records BDT and local students living with family typically have lower housing shares. The overspending risk check therefore requests USD inputs, while cross-dataset comparisons rely on percentage shares.
- App logs are simulated and the budget forecast assumes a constant daily spending rate.
