"""Robustness checks for the main results. Each check saves a CSV and prints its tables."""

import argparse
import copy
import hashlib

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.tree import export_text

from common.io import REPO_ROOT, save_csv
from common.metrics import pr_auc
from common.seed import set_all_seeds
from p1_monitoring_budget.src.campaigns import campaign_detection, make_campaign_ids
from p1_monitoring_budget.src.models import build_model
from p1_monitoring_budget.src.preprocess import (
    get_feature_columns,
    load_clean_data,
    load_config,
    split_data,
)
from p1_monitoring_budget.src.sampling import (
    attack_aware_mask,
    host_keyed_mask,
    make_mask,
    suspicion_scores,
    train_scorer,
)

# Folder for the result files
RESULTS_DIR = REPO_ROOT / "p1_monitoring_budget" / "results"

# Budgets shown in the tables
SHOW_BUDGETS = [0.001, 0.01, 0.05, 0.1]


def show(title, table):
    # Print a title and a table
    print(title)
    print(table.to_string())
    print()


def smallest_budget(means):
    # Walk down from the largest budget while detection stays at or above 0.9
    found = np.nan
    for budget in sorted(means, reverse=True):
        if means[budget] >= 0.9:
            found = budget
        else:
            break
    return found


def hash_numbers(unique_keys, seed):
    # One number between 0 and 1 for every key (same formula as host_keyed_mask)
    out = np.empty(len(unique_keys))
    for i, key in enumerate(unique_keys):
        digest = hashlib.blake2b(f"{seed}|{key}".encode(), digest_size=8).digest()
        out[i] = int.from_bytes(digest, "big") / 2**64
    return out


def check1_keys(config, df):
    # Host-keyed sampling with a source-IP key and with a (source, destination) key
    train, scorer, test = split_data(df, config)
    cc = config["campaigns"]
    y = test["Label"].to_numpy()
    ids, k = make_campaign_ids(test, cc["primary_columns"], cc["min_flows"])

    rows, info = [], []
    for name, key_cols in [("source_ip", ["IPV4_SRC_ADDR"]), ("src_dst_pair", ["IPV4_SRC_ADDR", "IPV4_DST_ADDR"])]:
        # Join the key columns into one text key per flow
        keys = test[key_cols[0]].astype(str)
        for col in key_cols[1:]:
            keys = keys + "|" + test[col].astype(str)
        codes, unique_keys = pd.factorize(keys)

        # The shortcut must give the same mask as host_keyed_mask
        same = np.array_equal(hash_numbers(unique_keys, 0)[codes] < 0.1, host_keyed_mask(test, 0.1, 0, key_cols))
        assert same, "the shortcut differs from host_keyed_mask"
        info.append({
            "key": name,
            "keys_in_test_set": len(unique_keys),
            "keys_with_attacks": int(pd.Series(codes[y == 1]).nunique()),
            "same_mask_check": same,
        })

        # 100 different hash seeds
        for hash_seed in range(100):
            numbers = hash_numbers(unique_keys, hash_seed)[codes]
            for budget in config["budgets"]:
                mask = numbers < budget
                rows.append({
                    "key": name, "hash_seed": hash_seed, "budget": budget,
                    "realized_rate": float(mask.mean()),
                    "attack_flows_kept": float(mask[y == 1].mean()),
                    "campaigns_with_a_kept_flow": campaign_detection(ids, k, mask),
                })

    result = pd.DataFrame(rows)
    save_csv(result, RESULTS_DIR / "robust1_keys.csv")
    show("1. keys in the test set", pd.DataFrame(info).set_index("key"))

    # Summary for each key and budget
    out = []
    for (key, budget), g in result.groupby(["key", "budget"]):
        out.append({
            "key": key, "budget": budget,
            "share_of_seeds_with_no_attack_flow": round((g["attack_flows_kept"] == 0).mean(), 2),
            "attack_flows_kept_mean": round(g["attack_flows_kept"].mean(), 4),
            "attack_flows_kept_p2.5": round(g["attack_flows_kept"].quantile(0.025), 4),
            "attack_flows_kept_p97.5": round(g["attack_flows_kept"].quantile(0.975), 4),
            "campaigns_with_a_kept_flow_mean": round(g["campaigns_with_a_kept_flow"].mean(), 4),
            "realized_rate_min": round(g["realized_rate"].min(), 4),
            "realized_rate_max": round(g["realized_rate"].max(), 4),
        })
    show("1. host-keyed sampling with two keys (100 hash seeds, no model needed)", pd.DataFrame(out).set_index(["key", "budget"]))


def check2_scorer(config, df):
    # Policy D with the normal scorer and with a scorer that cannot read the destination port
    cols = get_feature_columns(df, config, "main")
    cc = config["campaigns"]
    floor = config["sampling"]["suspicion_floor"]
    train, scorer, test = split_data(df, config)
    y = test["Label"].to_numpy()
    ids, k = make_campaign_ids(test, cc["primary_columns"], cc["min_flows"])

    # One random forest, trained on the full training set
    set_all_seeds(0)
    model = build_model("random_forest", config, 0)
    model.fit(train[cols], train["Label"])
    flagged_all = model.predict_proba(test[cols])[:, 1] >= 0.5
    print("check 2: random forest trained")

    base = config["sampling"]["scorer_features"]
    variants = {"with_port": base, "without_port": [c for c in base if c != "L4_DST_PORT"]}

    rows = []
    for name, features in variants.items():
        cfg = copy.deepcopy(config)
        cfg["sampling"]["scorer_features"] = features
        tree = train_scorer(scorer, cfg, 0)
        suspicion = suspicion_scores(tree, test, cfg)

        # What the scorer reads, and how well it separates the classes at 0.5
        print("2. scorer tree:", name, features)
        print(export_text(tree, feature_names=features, show_weights=True))
        print("   scorer at 0.5: attack recall", round((suspicion[y == 1] >= 0.5).mean(), 4),
              "| benign flagged", round((suspicion[y == 0] >= 0.5).mean(), 4))
        print()

        for seed in config["seeds"]:
            for budget in config["budgets"]:
                mask = attack_aware_mask(suspicion, budget, seed, floor)
                flagged = flagged_all & mask
                rows.append({
                    "variant": name, "seed": seed, "budget": budget,
                    "attack_flows_kept": float(mask[y == 1].mean()),
                    "recall": float(flagged[y == 1].mean()),
                    "false_alarms_per_100k": float(flagged[y == 0].mean() * 100_000),
                    "campaign_primary": campaign_detection(ids, k, flagged),
                })

    result = pd.DataFrame(rows)
    save_csv(result, RESULTS_DIR / "robust2_scorer.csv")

    shown = result[result["budget"].isin(SHOW_BUDGETS)]
    for metric in ["recall", "campaign_primary", "false_alarms_per_100k"]:
        show(f"2. policy D, {metric}, mean over 5 mask seeds",
             shown.pivot_table(index="budget", columns="variant", values=metric).round(4))

    # Smallest budget with 90% campaign detection
    means = result.groupby(["variant", "budget"])["campaign_primary"].mean().reset_index()
    smallest = {v: smallest_budget(g.set_index("budget")["campaign_primary"].to_dict()) for v, g in means.groupby("variant")}
    show("2. smallest budget with 90% campaign detection", pd.Series(smallest, name="smallest_budget_90").to_frame())


def check3_grouped(config, df):
    # Split by host pair: no (source, destination) pair is in both train and test
    cols = get_feature_columns(df, config, "main")
    cc = config["campaigns"]
    key_cols = config["sampling"]["host_key_columns"]
    pair = df[key_cols[0]].astype(str) + "|" + df[key_cols[1]].astype(str)
    groups, _ = pd.factorize(pair)

    rows = []
    for split_seed in range(5):
        splitter = GroupShuffleSplit(n_splits=1, test_size=0.3, random_state=split_seed)
        train_idx, test_idx = next(splitter.split(df, groups=groups))
        train, test = df.iloc[train_idx], df.iloc[test_idx]
        y = test["Label"].to_numpy()

        # No pair may be in both parts
        assert set(groups[train_idx]).isdisjoint(groups[test_idx])
        ids, k = make_campaign_ids(test, cc["primary_columns"], cc["min_flows"])

        for name in ["random_forest", "lightgbm"]:
            set_all_seeds(0)
            model = build_model(name, config, 0)
            model.fit(train[cols], train["Label"])
            scores = model.predict_proba(test[cols])[:, 1]
            flagged = scores >= 0.5

            # Recall for each attack class with at least 20 test flows
            class_recall = {}
            for c in sorted(test["Attack"].unique()):
                members = (test["Attack"] == c).to_numpy()
                if c != "Benign" and members.sum() >= 20:
                    class_recall[c] = float(flagged[members].mean())
            worst = min(class_recall, key=class_recall.get)

            rows.append({
                "split_seed": split_seed, "model": name,
                "train_flows": len(train), "test_flows": len(test),
                "train_attack": int(train["Label"].sum()), "test_attack": int(y.sum()),
                "test_pairs": int(pd.Series(groups[test_idx]).nunique()),
                "test_pairs_with_attacks": int(pd.Series(groups[test_idx][y == 1]).nunique()),
                "campaigns": k,
                "recall": round(float(flagged[y == 1].mean()), 4),
                "false_alarms_per_100k": round(float(flagged[y == 0].mean() * 100_000), 1),
                "pr_auc": round(pr_auc(y, scores), 4),
                "campaigns_detected_no_sampling": round(campaign_detection(ids, k, flagged), 4),
                "lowest_class": worst, "lowest_class_recall": round(class_recall[worst], 4),
            })
            print("check 3: split", split_seed, name, "recall", rows[-1]["recall"])

    result = pd.DataFrame(rows)
    save_csv(result, RESULTS_DIR / "robust3_grouped.csv")
    show("3. whole host pairs held out (no sampling)", result.set_index(["split_seed", "model"]))


def check4_splits(config, df):
    # The main split (seed 0) and two other random splits, random forest, regime (i)
    cols = get_feature_columns(df, config, "main")
    cc = config["campaigns"]
    floor = config["sampling"]["suspicion_floor"]

    rows, info = [], []
    for split_seed in [0, 1, 2]:
        cfg = copy.deepcopy(config)
        cfg["split"]["seed"] = split_seed
        train, scorer, test = split_data(df, cfg)
        y = test["Label"].to_numpy()
        ids, k = make_campaign_ids(test, cc["primary_columns"], cc["min_flows"])
        info.append({"split_seed": split_seed, "test_flows": len(test),
                     "test_attack_flows": int(y.sum()), "campaigns": k})

        for seed in config["seeds"]:
            # Train one random forest on this training set
            set_all_seeds(seed)
            model = build_model("random_forest", config, seed)
            model.fit(train[cols], train["Label"])
            flagged_all = model.predict_proba(test[cols])[:, 1] >= 0.5

            # The scorer of the attack-aware policy is trained on the scorer split
            tree = train_scorer(scorer, config, seed)
            suspicion = suspicion_scores(tree, test, config)

            for policy in config["sampling"]["policies"]:
                for budget in config["budgets"]:
                    if policy == "attack_aware":
                        mask = attack_aware_mask(suspicion, budget, seed, floor)
                    else:
                        mask = make_mask(policy, test, budget, seed, config)
                    flagged = flagged_all & mask
                    rows.append({
                        "split_seed": split_seed, "seed": seed, "policy": policy, "budget": budget,
                        "recall": float(flagged[y == 1].mean()),
                        "fpr": float(flagged[y == 0].mean()),
                        "campaign_primary": campaign_detection(ids, k, flagged),
                    })
            print("check 4: split", split_seed, "seed", seed, "done")

    result = pd.DataFrame(rows)
    save_csv(result, RESULTS_DIR / "robust4_splits.csv")
    show("4. test sets", pd.DataFrame(info).set_index("split_seed"))

    shown = result[result["budget"].isin(SHOW_BUDGETS)]
    for metric in ["recall", "campaign_primary"]:
        show(f"4. {metric}, mean over 5 seeds (columns = split seed)",
             shown.pivot_table(index=["policy", "budget"], columns="split_seed", values=metric).round(4))

    # Smallest budget with 90% campaign detection for each split and policy
    means = result.groupby(["split_seed", "policy", "budget"])["campaign_primary"].mean().reset_index()
    out = []
    for (split_seed, policy), g in means.groupby(["split_seed", "policy"]):
        out.append({"split_seed": split_seed, "policy": policy,
                    "smallest_budget_90": smallest_budget(g.set_index("budget")["campaign_primary"].to_dict())})
    show("4. smallest budget with 90% primary campaign detection",
         pd.DataFrame(out).pivot(index="policy", columns="split_seed", values="smallest_budget_90"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", choices=["1", "2", "3", "4", "all"], default="all")
    args = parser.parse_args()

    config = load_config()
    df = load_clean_data(config)
    checks = {"1": check1_keys, "2": check2_scorer, "3": check3_grouped, "4": check4_splits}
    for number in ["1", "2", "3", "4"]:
        if args.check in (number, "all"):
            checks[number](config, df)
    print("Done")