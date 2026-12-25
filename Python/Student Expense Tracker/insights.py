# ==========================================
# Project : Student Expense Tracker 2.0
# File    : insights.py
# Purpose : New data-science features used by main.py
#           (Pandas reports, Matplotlib charts, budget
#            forecast, K-Means profile, overspend risk)
# ==========================================

import os
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from data_prep import CATEGORIES, KAGGLE_CLEAN, clean_app_data

FIG_DIR = "figures"
MODEL_DIR = "models"
RISK_MODELS = ("Logistic Regression", "Decision Tree", "KNN")


def to_dataframe(expenses):
    """List of Expense objects -> clean pandas DataFrame."""
    df = pd.DataFrame([e.to_dict() for e in expenses],
                      columns=["id", "title", "amount", "category", "date"])
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.strftime("%Y-%m")
    df["weekday"] = df["date"].dt.day_name()
    return df


# ------------------------------------------
# 8. Monthly report (Pandas)
# ------------------------------------------
def monthly_report(df):
    table = df.pivot_table(index="month", columns="category", values="amount",
                           aggfunc="sum", fill_value=0)
    table = table.reindex(columns=list(CATEGORIES), fill_value=0)
    table["TOTAL"] = table.sum(axis=1)
    print("\nSpending per month and category (Tk):")
    print(table.round(0).to_string())

    for month, part in df.groupby("month"):
        days = part["date"].dt.days_in_month.iloc[0]
        top = part.loc[part["amount"].idxmax()]
        busiest = part.groupby("weekday")["amount"].sum().idxmax()
        print(f"\n{month}: total {part['amount'].sum():.0f} Tk, "
              f"average {part['amount'].sum() / days:.0f} Tk/day, "
              f"{len(part)} expenses")
        print(f"   biggest expense : {top['title']} ({top['amount']:.0f} Tk on {top['date'].date()})")
        print(f"   busiest weekday : {busiest}")


# ------------------------------------------
# 9. Charts (Matplotlib)
# ------------------------------------------
def show_charts(df):
    os.makedirs(FIG_DIR, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8))

    # (a) share of each category
    by_cat = df.groupby("category")["amount"].sum().reindex(list(CATEGORIES)).dropna()
    axes[0].pie(by_cat, labels=by_cat.index, autopct="%1.0f%%", startangle=90)
    axes[0].set_title("Spending by category")

    # (b) daily spending and cumulative total
    daily = df.groupby("date")["amount"].sum()
    axes[1].bar(daily.index, daily.values, color="#7aa6c2", label="Daily")
    ax2 = axes[1].twinx()
    ax2.plot(daily.index, daily.cumsum().values, color="#c0392b", label="Cumulative")
    axes[1].set_title("Daily spending over time")
    axes[1].set_ylabel("Tk per day")
    ax2.set_ylabel("Cumulative Tk")
    axes[1].tick_params(axis="x", rotation=45)

    # (c) average spending by weekday
    order = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    by_day = df.groupby("weekday")["amount"].sum().reindex(order, fill_value=0)
    axes[2].bar([d[:3] for d in order], by_day.values, color="#5b8c5a")
    axes[2].set_title("Total spending by weekday")
    axes[2].set_ylabel("Tk")

    fig.tight_layout()
    path = os.path.join(FIG_DIR, "my_spending_charts.png")
    fig.savefig(path, dpi=120)
    print(f"Chart saved to {path} (close the window to continue)")
    plt.show()


# ------------------------------------------
# 10. Budget forecast (NumPy linear trend)
# ------------------------------------------
def budget_forecast(df, budget):
    month = df["month"].max()                         # latest month in the data
    part = df[df["month"] == month]
    daily = part.groupby(part["date"].dt.day)["amount"].sum()
    days_in_month = part["date"].dt.days_in_month.iloc[0]
    last_day = int(daily.index.max())

    # cumulative spending for every day 1..last_day
    cum = daily.reindex(range(1, last_day + 1), fill_value=0).cumsum()
    spent = cum.iloc[-1]

    # straight-line fit: cumulative = slope * day + intercept
    if last_day >= 2:
        slope, intercept = np.polyfit(cum.index, cum.values, 1)
        forecast = slope * days_in_month + intercept
    else:
        forecast = spent * days_in_month
    forecast = max(forecast, spent)

    print(f"\nMonth {month}: spent {spent:.0f} Tk in {last_day} days "
          f"({spent / budget * 100:.0f}% of budget {budget:.0f} Tk)")
    print(f"Forecast for the full month ({days_in_month} days): {forecast:.0f} Tk")
    left_days = days_in_month - last_day
    if forecast > budget:
        print(f"WARNING: at this speed you will go over budget by {forecast - budget:.0f} Tk.")
        if left_days > 0:
            safe = max(budget - spent, 0) / left_days
            print(f"To stay inside the budget, spend at most {safe:.0f} Tk/day for the next {left_days} days.")
    else:
        print(f"Good: you should finish {budget - forecast:.0f} Tk under budget.")

    # which category grew the most compared with last month
    months = sorted(df["month"].unique())
    if len(months) >= 2:
        prev = df[df["month"] == months[-2]].groupby("category")["amount"].sum()
        now = part.groupby("category")["amount"].sum()
        change = (now - prev).dropna().sort_values(ascending=False)
        if len(change) > 0 and change.iloc[0] > 0:
            print(f"Biggest increase vs {months[-2]}: {change.index[0]} (+{change.iloc[0]:.0f} Tk)")


# ------------------------------------------
# 11. Compare with other students (K-Means)
# ------------------------------------------
def _load(name):
    path = os.path.join(MODEL_DIR, name)
    if not os.path.exists(path):
        print("Model files not found. Run:  python data_prep.py  then  python train_models.py")
        return None
    return joblib.load(path)


def compare_with_students(df):
    saved = _load("kmeans.joblib")
    if saved is None:
        return
    km, names, profile = saved["model"], saved["names"], saved["profile"]

    totals = df.groupby("category")["amount"].sum().reindex(list(CATEGORIES), fill_value=0)
    my_share = totals / totals.sum() * 100
    share_cols = []
    for c in CATEGORIES:
        share_cols.append(f"{c}_share")
    students = pd.read_csv(KAGGLE_CLEAN)
    avg_share = students[share_cols].mean().values

    print(f"\n{'Category':<12}{'You':>8}{'Students':>10}")
    for c, mine, avg in zip(CATEGORIES, my_share, avg_share):
        print(f"{c:<12}{mine:>7.1f}%{avg:>9.1f}%")

    row = pd.DataFrame([my_share.values], columns=[f"{c}_share" for c in CATEGORIES])
    cluster = int(km.predict(row)[0])
    print(f"\nYour spending type (K-Means): {names[cluster]}")
    print("Typical shares of this type: " + ", ".join(
        f"{c} {v:.0f}%" for c, v in zip(CATEGORIES, profile.loc[cluster].values)))
    print("Note: students in the dataset pay rent (Bills). If you live with family your Bills share is lower.")

    x = np.arange(len(CATEGORIES))
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(x - 0.2, my_share.values, 0.4, label="You", color="#2e86c1")
    ax.bar(x + 0.2, avg_share, 0.4, label="Average student (dataset)", color="#aab7b8")
    ax.set_xticks(x, CATEGORIES)
    ax.set_ylabel("% of monthly spending")
    ax.set_title(f"Your spending mix vs other students  -  type: {names[cluster]}")
    ax.legend()
    fig.tight_layout()
    os.makedirs(FIG_DIR, exist_ok=True)
    fig.savefig(os.path.join(FIG_DIR, "compare_with_students.png"), dpi=120)
    plt.show()


# ------------------------------------------
# 12. Overspending risk (3 classifiers: LR, Tree, KNN)
# ------------------------------------------
def overspend_risk(profile):
    """profile: dict with monthly_income, financial_aid (USD), age, gender,
    year_in_school, major, preferred_payment_method."""
    row = pd.DataFrame([profile])
    print(f"\n{'Model':<22}{'Prediction':<16}Chance of overspending")
    chances = []
    for name in RISK_MODELS:
        model = _load(name.lower().replace(" ", "_") + ".joblib")
        if model is None:
            return
        p = model.predict_proba(row)[0, 1]
        chances.append(p)
        label = "OVERSPEND" if p >= 0.5 else "Within budget"
        print(f"{name:<22}{label:<16}{p * 100:.0f}%")
    avg = float(np.mean(chances))
    if avg >= 0.7:
        level = "HIGH"
    elif avg >= 0.4:
        level = "MEDIUM"
    else:
        level = "LOW"
    print(f"\nOverall risk: {level} ({avg * 100:.0f}%)")
    students = pd.read_csv(KAGGLE_CLEAN)
    typical = students["total_monthly_spending"].median()
    available = profile["monthly_income"] + profile["financial_aid"]
    print(f"You have {available:.0f} USD; a typical student in the dataset spends {typical:.0f} USD/month.")


# ------------------------------------------
# 13 / 14. Import and export CSV
# ------------------------------------------
def import_csv(path, member=None):
    """Read a raw expense CSV, clean it with data_prep.clean_app_data and
    return a clean DataFrame (optionally only one member's rows)."""
    raw = pd.read_csv(path)
    if member and "member" in raw.columns:
        raw = raw[raw["member"] == member]
    clean, log = clean_app_data(raw, today=pd.Timestamp.today().strftime("%Y-%m-%d"))
    for line in log:
        print(" -", line)
    return clean


def export_csv(df, path="data/processed/my_expenses_export.csv"):
    out = df[["id", "title", "amount", "category", "date"]].copy()
    out["date"] = out["date"].dt.strftime("%Y-%m-%d")
    out.to_csv(path, index=False)
    print(f"Exported {len(out)} rows to {path}")
