# ==========================================
# Project : Student Expense Tracker 2.0
# File    : train_models.py
# Purpose : Train and evaluate 4 models on the cleaned
#           Kaggle data (one model per group member).
#
#   Task 1 (classification): Will a student OVERSPEND this month?
#       target  = overspend (monthly spending > income + financial aid)
#       inputs  = what is known at the START of the month:
#                 income, financial aid, age, gender, year, major,
#                 payment method  (the spending columns are NOT used,
#                 otherwise the answer would simply be calculated)
#       Model 1: Logistic Regression
#       Model 2: Decision Tree
#       Model 3: K-Nearest Neighbors (KNN)
#
#   Task 2 (clustering): What TYPE of spender is a student?
#       inputs  = share (%) of spending in the 5 app categories
#       Model 4: K-Means
#
# Run:  python train_models.py   (after data_prep.py)
# Output: models/*.joblib, models/metrics.json
# ==========================================

import os
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score, GridSearchCV
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.dummy import DummyClassifier
from sklearn.cluster import KMeans
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, confusion_matrix, silhouette_score)

from data_prep import KAGGLE_CLEAN, CATEGORIES

SEED = 42
NUM_FEATURES = ["monthly_income", "financial_aid", "age"]
CAT_FEATURES = ["gender", "year_in_school", "major", "preferred_payment_method"]
SHARE_FEATURES = []
for c in CATEGORIES:
    SHARE_FEATURES.append(f"{c}_share")
TARGET = "overspend"


def load_data(path=KAGGLE_CLEAN):
    return pd.read_csv(path)


def split_data(df):
    X = df[NUM_FEATURES + CAT_FEATURES]
    y = df[TARGET]
    # 80% train / 20% test, same overspend ratio in both parts
    return train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)


def make_preprocessor():
    # numbers -> standard scale, text -> one-hot columns
    return ColumnTransformer([
        ("num", StandardScaler(), NUM_FEATURES),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_FEATURES),
    ])


def build_classifiers():
    """The 3 classification models, each inside a Pipeline with preprocessing."""
    models = {
        "Logistic Regression": Pipeline([
            ("prep", make_preprocessor()),
            ("model", LogisticRegression(max_iter=1000)),
        ]),
        "Decision Tree": GridSearchCV(
            Pipeline([("prep", make_preprocessor()),
                      ("model", DecisionTreeClassifier(random_state=SEED))]),
            param_grid={"model__max_depth": [2, 3, 4, 5, 6, 8],
                        "model__min_samples_leaf": [1, 5, 10, 20]},
            cv=5, scoring="f1"),
        "KNN": GridSearchCV(
            Pipeline([("prep", make_preprocessor()),
                      ("model", KNeighborsClassifier())]),
            param_grid={"model__n_neighbors": [3, 5, 7, 9, 11, 15, 21, 31],
                        "model__weights": ["uniform", "distance"]},
            cv=5, scoring="f1"),
    }
    return models


def evaluate(model, X_test, y_test):
    pred = model.predict(X_test)
    prob = model.predict_proba(X_test)[:, 1]
    return {
        "accuracy": accuracy_score(y_test, pred),
        "precision": precision_score(y_test, pred, zero_division=0),
        "recall": recall_score(y_test, pred),
        "f1": f1_score(y_test, pred),
        "roc_auc": roc_auc_score(y_test, prob),
        "confusion_matrix": confusion_matrix(y_test, pred).tolist(),
    }


def train_classifiers(df):
    """Train baseline + 3 models. Returns fitted models and a metrics table."""
    X_train, X_test, y_train, y_test = split_data(df)
    fitted, results = {}, {}

    # Baseline: always guess the most common class (shows what "no skill" scores)
    base = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
    results["Baseline (majority)"] = evaluate(base, X_test, y_test)

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    for name, model in build_classifiers().items():
        model.fit(X_train, y_train)
        if hasattr(model, "best_estimator_"):
            best = model.best_estimator_
        else:
            best = model
        scores = evaluate(best, X_test, y_test)
        scores["cv_accuracy_mean"] = cross_val_score(best, X_train, y_train, cv=cv).mean()
        if hasattr(model, "best_params_"):
            scores["best_params"] = model.best_params_
        fitted[name] = best
        results[name] = scores
    return fitted, results, (X_train, X_test, y_train, y_test)


def lr_coefficients(lr_pipeline):
    """Logistic Regression coefficients with readable feature names.
    Inputs are standardised, so a bigger size = a stronger effect;
    a negative sign = more of it LOWERS the chance of overspending."""
    raw_names = lr_pipeline.named_steps["prep"].get_feature_names_out()
    names = []
    for n in raw_names:
        names.append(n.split("__")[1])
    values = lr_pipeline.named_steps["model"].coef_[0]
    coef = pd.Series(values, index=names)
    return coef.reindex(coef.abs().sort_values(ascending=False).index)


def choose_k(df, k_values=range(2, 9)):
    """Elbow (inertia) and silhouette score for each k."""
    X = StandardScaler().fit_transform(df[SHARE_FEATURES])
    rows = []
    for k in k_values:
        km = KMeans(n_clusters=k, n_init=10, random_state=SEED).fit(X)
        rows.append({"k": k, "inertia": km.inertia_, "silhouette": silhouette_score(X, km.labels_)})
    return pd.DataFrame(rows)


def train_kmeans(df, k=3):
    model = Pipeline([("scale", StandardScaler()),
                      ("model", KMeans(n_clusters=k, n_init=10, random_state=SEED))])
    labels = model.fit_predict(df[SHARE_FEATURES])
    X = model.named_steps["scale"].transform(df[SHARE_FEATURES])
    sil = silhouette_score(X, labels)
    profile = df.assign(cluster=labels).groupby("cluster")[SHARE_FEATURES].mean()
    return model, labels, sil, profile


def name_clusters(profile, df):
    """Give every cluster a readable name from the categories where it is
    clearly above average (difference measured in standard deviations)."""
    labels = {"Food": "Foodie", "Transport": "Commuter", "Bills": "Rent-Heavy",
              "Education": "Study-Focused", "Other": "Lifestyle"}
    z = (profile - profile.mean()) / df[SHARE_FEATURES].std()
    names = {}
    for cluster, row in z.iterrows():
        top = row.sort_values(ascending=False)
        words = [labels[top.index[0].replace("_share", "")]]
        if top.iloc[1] > 0.3:                    # second category also clearly high
            words.append(labels[top.index[1].replace("_share", "")])
        names[int(cluster)] = " & ".join(words)
    return names


def main():
    df = load_data()

    print("=== Classification: will the student overspend? ===")
    fitted, results, _ = train_classifiers(df)
    # Summary table
    table_rows = {}
    for model_name, metrics in results.items():
        row = {}
        for key, value in metrics.items():
            if key not in ("confusion_matrix", "best_params"):
                row[key] = value
        table_rows[model_name] = row
    table = pd.DataFrame(table_rows).T
    with pd.option_context("display.width", 200, "display.max_columns", None):
        print(table.round(3))

    print("\nLogistic Regression coefficients (top 5 by size):")
    print(lr_coefficients(fitted["Logistic Regression"]).head().round(3))

    print("\n=== Clustering: spending types ===")
    print(choose_k(df).round(3))
    km, labels, sil, profile = train_kmeans(df, k=3)
    names = name_clusters(profile, df)
    print(f"K-Means k=3 silhouette = {sil:.3f}")
    print(profile.round(1).assign(name=pd.Series(names), size=pd.Series(labels).value_counts()))

    # save models for the app
    os.makedirs("models", exist_ok=True)
    for name, model in fitted.items():
        joblib.dump(model, f"models/{name.lower().replace(' ', '_')}.joblib")
    joblib.dump({"model": km, "names": names, "profile": profile}, "models/kmeans.joblib")

    def clean(v):
        if isinstance(v, (np.floating, np.integer)):
            return v.item()
        return v

    all_metrics = {}
    for model_name, metrics in results.items():
        cleaned_row = {}
        for key, value in metrics.items():
            cleaned_row[key] = clean(value)
        all_metrics[model_name] = cleaned_row

    all_metrics["K-Means"] = {
        "k": 3,
        "silhouette": float(sil),
        "cluster_names": names,
    }
    with open("models/metrics.json", "w") as f:
        json.dump(all_metrics, f, indent=2, default=str)
    print("\nModels saved in models/")


if __name__ == "__main__":
    main()
