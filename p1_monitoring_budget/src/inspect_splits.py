"""Look at the attack-aware scorer on three splits. Prints only, writes nothing."""

import copy

import pandas as pd
from sklearn.tree import export_text

from common.io import REPO_ROOT
from p1_monitoring_budget.src.inspect_scorer import keep_probabilities
from p1_monitoring_budget.src.preprocess import load_clean_data, load_config, split_data
from p1_monitoring_budget.src.sampling import suspicion_scores, train_scorer

# Folder with the saved results
R = REPO_ROOT / "p1_monitoring_budget" / "results"


def main():
    config = load_config()
    df = load_clean_data(config)
    columns = config["sampling"]["scorer_features"]
    floor = config["sampling"]["suspicion_floor"]

    # Policy D results saved by the robustness run
    saved = pd.read_csv(R / "robust4_splits.csv")
    saved = saved[saved["policy"] == "attack_aware"]

    rows = []
    for split_seed in [0, 1, 2]:
        # Same split as in check 4
        cfg = copy.deepcopy(config)
        cfg["split"]["seed"] = split_seed
        train, scorer, test = split_data(df, cfg)
        y = test["Label"].to_numpy()

        # The scorer tree of this split
        tree = train_scorer(scorer, cfg, 0)
        print("split", split_seed, "scorer tree. weights = [benign, attack] flows in the scorer split")
        print(export_text(tree, feature_names=columns, show_weights=True))

        # Suspicion of the test flows and the keep probabilities
        s = suspicion_scores(tree, test, cfg)
        keep1, _ = keep_probabilities(s, 0.01, floor)
        keep5, _ = keep_probabilities(s, 0.05, floor)

        # Test flows in each leaf
        leaves = tree.apply(test[columns])
        leaf = pd.DataFrame({"attack": y, "k5": keep5}).groupby(leaves)
        table = pd.DataFrame({"flows": leaf.size(), "attack_share": leaf["attack"].mean(), "keep@5%": leaf["k5"].mean()})
        print("test flows per leaf")
        print(table.round(4).to_string())
        print()

        def saved_recall(budget):
            part = saved[(saved["split_seed"] == split_seed) & (saved["budget"] == budget)]
            return round(float(part["recall"].mean()), 4)

        rows.append({
            "split_seed": split_seed,
            "scorer_flows": len(scorer),
            "scorer_attack": int(scorer["Label"].sum()),
            "scorer_attack_port<=10": int(((scorer["Label"] == 1) & (scorer["L4_DST_PORT"] <= 10)).sum()),
            "test_attack_port<=10": int(((test["Label"] == 1) & (test["L4_DST_PORT"] <= 10)).sum()),
            "scorer_recall@0.5": round(float((s[y == 1] >= 0.5).mean()), 4),
            "benign_flagged@0.5": round(float((s[y == 0] >= 0.5).mean()), 4),
            "expected_attack_kept@1%": round(float(keep1[y == 1].mean()), 4),
            "expected_attack_kept@5%": round(float(keep5[y == 1].mean()), 4),
            "saved_recall@1%": saved_recall(0.01),
            "saved_recall@5%": saved_recall(0.05),
        })

    print("summary per split")
    print(pd.DataFrame(rows).set_index("split_seed").to_string())


if __name__ == "__main__":
    main()