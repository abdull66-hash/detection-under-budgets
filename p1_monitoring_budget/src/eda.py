"""Data checks, EDA figures, label check and duration check."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common.io import REPO_ROOT, load_parquet, save_csv
from common.plotting import save_figure, set_style
from p1_monitoring_budget.src.preprocess import load_config

# Folder for the result files
RESULTS_DIR = REPO_ROOT / "p1_monitoring_budget" / "results"

# Features shown in the distribution figure
FEATURES = ["IN_BYTES", "OUT_BYTES", "IN_PKTS", "OUT_PKTS", "FLOW_DURATION_MILLISECONDS"]


def basic_checks(df):
    # Size, duplicates, missing values, infinite values and time columns
    print("shape:", df.shape)
    print("duplicate rows:", int(df.duplicated().sum()))
    print("missing values:", int(df.isna().sum().sum()))
    numeric = df.select_dtypes(include=[np.number])
    print("infinite values:", int(np.isinf(numeric).sum().sum()))
    time_cols = [c for c in df.columns if "TIME" in c.upper() or "DATE" in c.upper()]
    print("time columns:", time_cols)
    print()


def figure_class_balance(df):
    set_style()

    # Number of flows per class, largest first
    counts = df["Attack"].value_counts()
    print("flows per class")
    print(counts.to_string())
    print()

    # Horizontal bars on a log axis, so small classes stay visible
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.barh(counts.index[::-1], counts.values[::-1])
    ax.set_xscale("log")
    ax.set_xlabel("Number of flows (log scale)")
    ax.set_ylabel("Class")
    ax.set_title("NF-UNSW-NB15-v2: flows per class")

    # Write each count at the end of its bar
    for i, value in enumerate(counts.values[::-1]):
        ax.text(value * 1.1, i, f"{value:,}", va="center", fontsize=8)

    # Leave room on the right so the labels fit
    ax.set_xlim(right=counts.max() * 12)
    save_figure(fig, RESULTS_DIR / "eda_class_balance")
    plt.close(fig)


def figure_feature_distributions(df):
    set_style()

    # Quartiles for benign and attack flows
    rows = []
    for name in FEATURES:
        for label, group in [("benign", df[df["Label"] == 0]), ("attack", df[df["Label"] == 1])]:
            q = group[name].quantile([0.25, 0.5, 0.75])
            rows.append((name, label, q[0.25], q[0.5], q[0.75]))
    print("quartiles")
    print(pd.DataFrame(rows, columns=["feature", "class", "q25", "median", "q75"]).to_string(index=False))
    print()

    # Use a sample so the plot is fast
    sample = df.sample(n=200_000, random_state=0)

    # One small plot per feature
    fig, axes = plt.subplots(2, 3, figsize=(11, 6))
    axes = axes.flatten()
    for ax, name in zip(axes, FEATURES):
        # Log scale makes the big range easy to read
        benign = np.log10(1 + sample.loc[sample["Label"] == 0, name])
        attack = np.log10(1 + sample.loc[sample["Label"] == 1, name])
        ax.hist(benign, bins=40, alpha=0.6, density=True, label="benign")
        ax.hist(attack, bins=40, alpha=0.6, density=True, label="attack")
        ax.set_xlabel(f"log10(1 + {name})")
        ax.set_ylabel("Density")
        ax.legend()

    # Hide the empty last plot
    axes[-1].axis("off")
    fig.tight_layout()
    save_figure(fig, RESULTS_DIR / "eda_feature_distributions")
    plt.close(fig)


def label_check(df):
    # Count flows that return no bytes and flows with duration 0, for each class
    rows = []
    for name, group in df.groupby("Attack"):
        rows.append({
            "class": name,
            "flows": len(group),
            "zero_out_bytes": int((group["OUT_BYTES"] == 0).sum()),
            "zero_duration": int((group["FLOW_DURATION_MILLISECONDS"] == 0).sum()),
        })
    check = pd.DataFrame(rows)

    # Share of flows in each class
    check["zero_out_share"] = (check["zero_out_bytes"] / check["flows"]).round(3)
    check["zero_duration_share"] = (check["zero_duration"] / check["flows"]).round(3)
    print("label check")
    print(check.to_string(index=False))
    print()
    save_csv(check, RESULTS_DIR / "label_check.csv")


def duration_check(df):
    # Flows with a duration above 0 ms
    nonzero = df[df["FLOW_DURATION_MILLISECONDS"] > 0]

    # One row for every class
    rows = []
    for name, group in nonzero.groupby("Attack"):
        total = int((df["Attack"] == name).sum())
        d = group["FLOW_DURATION_MILLISECONDS"]
        rows.append({
            "class": name, "flows_with_duration": len(group),
            "share_of_class": round(len(group) / total, 3),
            "min": d.min(), "median": d.median(), "max": d.max(),
        })

    # One row for all attack flows together
    attacks = nonzero[nonzero["Label"] == 1]["FLOW_DURATION_MILLISECONDS"]
    rows.append({
        "class": "all_attack", "flows_with_duration": len(attacks),
        "share_of_class": round(len(attacks) / int((df["Label"] == 1).sum()), 3),
        "min": attacks.min(), "median": attacks.median(), "max": attacks.max(),
    })
    table = pd.DataFrame(rows)
    print("flows with a duration above 0 ms")
    print(table.to_string(index=False))
    print()
    save_csv(table, RESULTS_DIR / "duration_check.csv")


def main():
    # Load the saved parquet file
    config = load_config()
    df = load_parquet(REPO_ROOT / config["dataset"]["parquet"])

    basic_checks(df)
    figure_class_balance(df)
    figure_feature_distributions(df)
    label_check(df)
    duration_check(df)
    print("Done")


if __name__ == "__main__":
    main()