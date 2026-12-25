# ==========================================
# Project : Student Expense Tracker 2.0
# File    : data_prep.py
# Purpose : Data cleaning and preparation for
#           (A) the Kaggle Student Spending dataset
#           (B) our app's expense log
#
# Run:  python data_prep.py
# Output: data/processed/student_spending_clean.csv
#         data/processed/Group_members_expenses_clean.csv
# ==========================================

import json
import numpy as np
import pandas as pd

KAGGLE_RAW = "data/raw/student_spending.csv"
APP_RAW = "data/raw/Group_members_expenses.csv"
KAGGLE_CLEAN = "data/processed/student_spending_clean.csv"
APP_CLEAN = "data/processed/Group_members_expenses_clean.csv"

# Same 5 categories as the mid-term app (tuple = fixed)
CATEGORIES = ("Food", "Transport", "Bills", "Education", "Other")

# The 9 monthly spending columns of the Kaggle dataset
# (tuition is paid per semester, so it is not a monthly expense)
MONTHLY_COLS = ["housing", "food", "transportation", "books_supplies", "entertainment",
                "personal_care", "technology", "health_wellness", "miscellaneous"]

# How the 9 Kaggle columns map to the 5 categories of our app
CATEGORY_MAP = {
    "Food": ["food"],
    "Transport": ["transportation"],
    "Bills": ["housing"],
    "Education": ["books_supplies", "technology"],
    "Other": ["entertainment", "personal_care", "health_wellness", "miscellaneous"],
}

# Different spellings found in the app log -> correct category
CATEGORY_FIX = {
    "food": "Food",
    "transport": "Transport", "transportation": "Transport",
    "bill": "Bills", "bills": "Bills",
    "education": "Education", "edu": "Education",
    "other": "Other", "others": "Other",
}


# ------------------------------------------
# PART A: Kaggle dataset
# ------------------------------------------

def load_kaggle_raw(path=KAGGLE_RAW):
    return pd.read_csv(path)


def clean_kaggle(df, log=None):
    """Clean the Kaggle data. Every step writes a line into `log`."""
    if log is None:
        log = []
    df = df.copy()
    log.append(f"Raw shape: {df.shape}")

    # 1) drop the saved index column (it has no meaning)
    if "Unnamed: 0" in df.columns:
        df = df.drop(columns=["Unnamed: 0"])
        log.append("Dropped 'Unnamed: 0' (old row index)")

    # 2) missing values
    missing = int(df.isna().sum().sum())
    log.append(f"Missing values: {missing}")
    num_cols = df.select_dtypes("number").columns
    txt_cols = df.select_dtypes(exclude="number").columns
    if missing > 0:
        df[num_cols] = df[num_cols].fillna(df[num_cols].median())
        for c in txt_cols:
            df[c] = df[c].fillna(df[c].mode()[0])

    # 3) duplicate rows
    dups = int(df.duplicated().sum())
    df = df.drop_duplicates()
    log.append(f"Duplicate rows removed: {dups}")

    # 4) text columns: strip spaces and use one spelling
    for c in txt_cols:
        df[c] = df[c].astype(str).str.strip()
    label_parts = []
    for c in txt_cols:
        label_parts.append(f"{c}={sorted(df[c].unique())}")
    log.append("Categorical labels: " + "; ".join(label_parts))

    # 5) validity: money columns must not be negative, age must be sensible
    money = []
    for c in num_cols:
        if c != "age":
            money.append(c)
    bad = int((df[money] < 0).sum().sum()) + int((~df["age"].between(16, 40)).sum())
    log.append(f"Invalid values (negative money / impossible age): {bad}")
    df = df[(df[money] >= 0).all(axis=1) & df["age"].between(16, 40)]

    # 6) outliers with the IQR rule (we only report them, values are realistic)
    outliers = {}
    for c in num_cols:
        q1, q3 = df[c].quantile([0.25, 0.75])
        iqr = q3 - q1
        outliers[c] = int(((df[c] < q1 - 1.5 * iqr) | (df[c] > q3 + 1.5 * iqr)).sum())
    log.append(f"IQR outliers per column: {outliers}")

    # 7) ordered category for year in school
    df["year_in_school"] = pd.Categorical(
        df["year_in_school"], categories=["Freshman", "Sophomore", "Junior", "Senior"], ordered=True)

    log.append(f"Clean shape: {df.shape}")
    return df.reset_index(drop=True), log


def add_features(df):
    """Feature engineering: totals, balance, overspend flag and app-category shares."""
    df = df.copy()
    df["total_monthly_spending"] = df[MONTHLY_COLS].sum(axis=1)
    df["total_available"] = df["monthly_income"] + df["financial_aid"]
    df["balance"] = df["total_available"] - df["total_monthly_spending"]
    df["overspend"] = (df["balance"] < 0).astype(int)          # 1 = spends more than they have
    df["aid_ratio"] = df["financial_aid"] / df["total_available"]

    # spending grouped into the 5 categories of our app, and their share (%)
    for cat, cols in CATEGORY_MAP.items():
        df[f"{cat}_amt"] = df[cols].sum(axis=1)
        df[f"{cat}_share"] = df[f"{cat}_amt"] / df["total_monthly_spending"] * 100
    return df


# ------------------------------------------
# PART B: App expense log
# ------------------------------------------

def parse_amount(value):
    """'120 Tk' -> 120.0, '120' -> 120.0, bad text -> NaN"""
    if pd.isna(value):
        return np.nan
    text = str(value).lower().replace("tk", "").replace(",", "").strip()
    try:
        return float(text)
    except ValueError:
        return np.nan


def parse_date(value):
    """Accept YYYY-MM-DD and DD/MM/YYYY. Anything else -> NaT"""
    text = str(value).strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return pd.to_datetime(text, format=fmt)
        except ValueError:
            pass
    return pd.NaT


def clean_app_data(df, log=None, today="2026-11-30"):
    """Clean the expense log exported from the app."""
    if log is None:
        log = []
    df = df.copy()
    log.append(f"Raw rows: {len(df)}")

    # 1) exact duplicate rows (a file merged twice)
    dups = int(df.duplicated().sum())
    df = df.drop_duplicates()
    log.append(f"Duplicate rows removed: {dups}")

    # 2) categories: one spelling for each category
    before = df["category"].nunique()
    df["category"] = df["category"].astype(str).str.strip().str.lower().map(CATEGORY_FIX)
    log.append(f"Category spellings: {before} -> {df['category'].nunique()}")
    unknown = int(df["category"].isna().sum())
    df["category"] = df["category"].fillna("Other")
    log.append(f"Unknown categories set to 'Other': {unknown}")

    # 3) titles: remove extra spaces, Title Case, fill missing
    missing_title = int(df["title"].isna().sum())
    df["title"] = df["title"].fillna("Unknown").astype(str).str.strip().str.capitalize()
    log.append(f"Missing titles filled with 'Unknown': {missing_title}")

    # 4) amounts: text -> number
    text_amounts = int(df["amount"].astype(str).str.contains("Tk", case=False).sum())
    df["amount"] = df["amount"].apply(parse_amount)
    log.append(f"Amounts written with 'Tk' converted: {text_amounts}")

    # 5) dates: two formats -> one datetime; remove future dates
    df["date"] = df["date"].apply(parse_date)
    future = int((df["date"] > pd.Timestamp(today)).sum())
    bad_date = int(df["date"].isna().sum())
    df = df[df["date"].notna() & (df["date"] <= pd.Timestamp(today))]
    log.append(f"Rows with impossible/future dates removed: {future + bad_date}")

    # 6) invalid amounts: missing, zero or negative -> remove
    invalid = int((df["amount"].isna() | (df["amount"] <= 0)).sum())
    df = df[df["amount"] > 0]
    log.append(f"Rows with missing/zero/negative amount removed: {invalid}")

    # 7) typo outliers: amount far above what is normal for that category
    #    (more than 10x the category median, e.g. 12000 Tk for a lunch).
    #    The median is used because, unlike the mean, the typos cannot pull it up.
    limit = df.groupby("category")["amount"].transform("median") * 10
    typos = int((df["amount"] > limit).sum())
    df = df[df["amount"] <= limit]
    log.append(f"Typo outliers removed (> 10x category median): {typos}")

    # 8) same ID used twice after cleaning -> keep first
    id_dups = int(df.duplicated(subset=["id"]).sum())
    df = df.drop_duplicates(subset=["id"])
    log.append(f"Repeated IDs removed: {id_dups}")

    # 9) helper columns for analysis
    df["month"] = df["date"].dt.strftime("%Y-%m")
    df["weekday"] = df["date"].dt.day_name()
    df["is_weekend"] = df["date"].dt.dayofweek.isin([4, 5])   # Fri, Sat in Bangladesh

    log.append(f"Clean rows: {len(df)}")
    return df.sort_values(["member", "date"]).reset_index(drop=True), log


def load_app_json(path):
    """Read the mid-term app's JSON file into a DataFrame (used by main.py)."""
    try:
        with open(path) as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        data = []
    df = pd.DataFrame(data, columns=["id", "title", "amount", "category", "date"])
    df["member"] = "me"
    return df


# ------------------------------------------
# Run everything
# ------------------------------------------
def main():
    print("=== Kaggle dataset ===")
    kaggle, log = clean_kaggle(load_kaggle_raw())
    kaggle = add_features(kaggle)
    kaggle.to_csv(KAGGLE_CLEAN, index=False)
    for line in log:
        print(" -", line)
    print(f"Saved {KAGGLE_CLEAN}  {kaggle.shape}")

    print("\n=== App expense log ===")
    app, log = clean_app_data(pd.read_csv(APP_RAW))
    app.to_csv(APP_CLEAN, index=False)
    for line in log:
        print(" -", line)
    print(f"Saved {APP_CLEAN}  {app.shape}")


if __name__ == "__main__":
    main()
