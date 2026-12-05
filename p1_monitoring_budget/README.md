# Project 1: monitoring budget

How much machine-learning intrusion detection survives when only a fraction of the network flows can be monitored?

## Question

Monitoring every flow costs memory, bandwidth and CPU, so networks often keep only a fraction of their flow records. This project measures, for four sampling policies and budgets from 100% down to 0.1%, how many attack flows and how many attack campaigns are still detected, and how many false alarms come with them.

Hypotheses (set before the experiments):
- H1a: flow-level recall falls roughly in proportion to the budget.
- H1b: campaign-level detection stays high down to much lower budgets than flow-level recall.
- H1c: a cheap attack-aware two-stage sampler beats uniform sampling at low budgets, with some bias risk.

## Headline result

At a 1% budget, uniform sampling keeps flow-level attack recall at 0.0103 [0.0101, 0.0105] but still detects 0.5465 [0.5226, 0.5695] of the 243 attack campaigns (random forest, 5 seeds, 95% bootstrap intervals). An attack-aware sampler that uses labels through a small scorer detects 0.9358 [0.9218, 0.9465] of the campaigns on the main split, and 0.7432 to 0.7572 on two other random splits.

## Method

- **Data:** NF-UNSW-NB15-v2, 2,390,275 NetFlow records (95,053 attacks, 9 attack classes, no timestamps). Stratified split by attack class: 1,434,164 training, 239,028 scorer and 717,083 test flows. The test set keeps the natural class ratio.
- **Sampling policies** (sampling is simulated by choosing which flow records to keep):
  - uniform: every flow is kept with probability equal to the budget.
  - host-keyed: a seeded hash of the (source IP, destination IP) pair decides, so a pair is kept or dropped as a whole.
  - stratified: strata are protocol plus destination port class (261 in the test set), at least 1 flow per stratum, the rest in proportion.
  - attack-aware two-stage: a depth-3 decision tree reads 5 header fields of every flow and gives a suspicion score. Flows are kept with a probability proportional to it, scaled so that the expected share kept equals the budget. The tree is trained with labels on the separate scorer split.
- **Budgets and seeds:** 100%, 50%, 20%, 10%, 5%, 1% and 0.1% of the flows. 5 seeds. A flow that is not sampled counts as not flagged.
- **Models:** logistic regression, random forest and LightGBM, with balanced class weights and a threshold of 0.5. IPs and source ports are never features. The two TTL columns are dropped in the main run and kept in a sensitivity run. Regime (i): the model is trained on all training flows and tested on sampled test flows. Regime (ii): the model is also trained on a sample taken with the same policy and budget.
- **Metrics:** flow-level recall, false positive rate over all benign test flows, PR-AUC, macro-F1 (over the two classes benign and attack) and campaign-level detection. A campaign is a group of attack flows with the same attack class, source IP and destination IP and at least 10 test flows (243 campaigns, 35 with the coarser definition that uses only class and source IP). It counts as detected if at least one of its flows is sampled and flagged. Intervals are 95% bootstrap intervals over the seeds. Host-keyed sampling uses 100 hash seeds.

## Data

- **Source:** NF-UNSW-NB15-v2, University of Queensland (Sarhan, Layeghy, Portmann). The official page is https://staff.itee.uq.edu.au/marius/NIDS_datasets/ and the record is https://doi.org/10.48610/ffbb0c1.
- **Licence:** "Permitted Re-Use with Commercial Use Restriction". Non-commercial research only, with the citation given in [`data/README.md`](../data/README.md).
- **Download:** download the zip from the official page and unzip it inside `data/`. The data files are not in this repository. `python data/download.py` finds the CSV, compares its SHA1 with the official value and says what to do if the file is missing.

## How to reproduce

Tested with Python 3.12.3 on Windows 11. Run these commands from the repository folder:

```
python -m venv .venv
.venv\Scripts\Activate.ps1          (macOS and Linux: source .venv/bin/activate)
pip install -r requirements.txt
python run_all.py --quick           (about 2 minutes: tests, dataset check, parquet file, EDA)
python run_all.py                   (all steps)
```

- `make p1-quick` and `make p1` do the same if `make` is installed.
- `run_all.py` prints the time of every step, saves what each step prints in `p1_monitoring_budget/logs/` (not tracked by git) and stops at the first failure. `python run_all.py --start 8` continues from step 8.
- The scripts rewrite the files in `p1_monitoring_budget/results/`. `git status --short` afterwards shows whether your run matches the committed results.
- Settings (budgets, seeds, models, campaign definitions) are in [`configs/p1.yaml`](configs/p1.yaml).

## Results

Random forest, TTL columns dropped, regime (i), main split. Full captions are in [`results/figure_captions.md`](results/figure_captions.md).

![Flow-level recall vs budget](results/fig1_recall_vs_budget.png)

![Campaign-level detection vs budget](results/fig2_campaign_vs_budget.png)

![Recall vs false positive rate](results/fig3_recall_vs_fpr.png)

| policy | smallest budget, 90% campaigns (primary) | smallest budget, 90% campaigns (coarse) | recall at 1% | recall at 5% | campaigns detected at 1% | campaigns detected at 5% | false alarms per 100k benign at 5% | precision at 5% |
|---|---|---|---|---|---|---|---|---|
| uniform | 0.1 | 0.05 | 0.0103 [0.0101, 0.0105] | 0.0500 [0.0492, 0.0508] | 0.5465 [0.5226, 0.5695] | 0.8634 [0.8494, 0.8799] | 20.9 | 0.908 |
| stratified | 0.1 | 0.05 | 0.0172 [0.0171, 0.0174] | 0.0576 [0.0567, 0.0583] | 0.5753 [0.5646, 0.5918] | 0.8700 [0.8626, 0.8774] | 18.9 | 0.927 |
| attack-aware (uses labels) | 0.01 | 0.01 | 0.0949 [0.0931, 0.0964] | 0.4747 [0.4736, 0.4760] | 0.9358 [0.9218, 0.9465] | 0.9909 [0.9868, 0.9942] | 190.7 | 0.912 |
| host-keyed* | 1.0 | 0.5 | 0.0093 [0.0000, 0.0575] | 0.0457 [0.0000, 0.1271] | 0.0095 [0.0000, 0.0496] | 0.0462 [0.0000, 0.1235] | 14.6 | 0.89 |

\* Host-keyed: the intervals are the 2.5% to 97.5% range over 100 hash seeds, not bootstrap intervals. Its smallest budgets come from the 5-seed run. Its realized share of kept flows differs a lot from the budget.

What the results show:
- **Uniform sampling:** recall is about the budget times the recall without sampling (0.998), as expected. Campaign detection is explained by the campaign sizes: the observed values are within 0.02 of the formula 1 - (1 - p·r)^n averaged over the real campaigns (median 87 flows).
- **Attack-aware sampler:** it reaches 90% campaign detection at a 1% budget on the main split and at 5% on two other random splits. Uniform and stratified need 10% and host-keyed 100% on all three splits. At the same budget it raises more false alarms than uniform, but it also finds many more attacks, and the precision of the flagged flows is the same (0.912 against 0.908 at 5%).
- **Stratified:** it beats uniform only at the lowest budgets, because 249 of the 261 strata contain only attack flows. This is a property of the dataset, not of stratified sampling in general.
- **Host-keyed:** its mean recall is close to uniform, but at a 0.1% budget 98 of 100 hash seeds keep no attack flow.
- **Training on sampled data (regime ii):** recall and campaign detection change by at most 0.007 for random forest in the checked cells (0.0091 for the other two models). False alarms of the attack-aware sampler are lower in regime (ii) (96.6 against 190.7 per 100,000 benign flows at 5%, random forest).
- **TTL columns:** with no sampling, random forest recall is 0.9982 without them and 0.9984 with them. At a 5% budget the difference is at most 0.0001 for all four policies.

More numbers and checks: [`results/baseline_notes.md`](results/baseline_notes.md), [`results/regime_notes.md`](results/regime_notes.md) and [`results/sampling_notes.md`](results/sampling_notes.md).

## Limitations

- One dataset, and sampling is simulated on exported flow records. Flows are sampled after export, so packet-level effects (such as flow shortening) do not appear. Nothing was checked on live traffic.
- The data has no timestamps, so the split is stratified and random, not by time. The main results use one fixed split. On two other random splits the attack-aware sampler is weaker (recall at 5%: 0.4747, 0.3358, 0.3375). Its scorer is a depth-3 tree with 8 leaves and the tree differs between splits. The other three policies hardly change.
- The attack-aware sampler uses labels through its scorer, and its scorer reads every flow, so it reduces what the detector receives, not what is looked at. Its gain depends on header patterns in this testbed (for example flows with destination port 0).
- Detection is easy in this dataset (recall without sampling is 0.998), so recall under sampling is mostly set by how many attack flows get sampled.
- Only 4 source IPs send attacks, and the test set has 243 campaigns (35 with the coarser definition). Campaign sizes come from the 30% test split. The campaign definition is my own, because no 1-minute window is available. Detection of unseen attackers was not tested.
- Host-keyed sampling uses the (source, destination) pair as its key, not the source IP, because only 4 of the 38 source IPs in the test set carry attacks (see check 1 in `results/regime_notes.md`).
- Label quality is not verified. 38% of the attack flows return zero bytes (more than 80% in Analysis, Backdoor and Generic). They may be real probes or attempted attacks that were labelled as attacks. All flows are kept.
- The two TTL columns separate attacks from benign flows almost perfectly (the dataset authors dropped them as well). The cause is unknown. The flow duration column is either 0 or about 4.29 million ms, so it works like a yes/no flag. The cause is unknown.
- Intervals show randomness of training and sampling only, because the split is fixed. Macro-F1 is over two classes, and per-class recall counts any attack flag, not the exact class.

## Related work and acknowledgements

The closest work is Alikhanov et al. (2022), who study ML intrusion detection under packet sampling on CIC-IDS-2018. The literature review with 14 papers, the gap statement and the list of choices taken from the papers is in [`../docs/literature/p1_lit_review.md`](../docs/literature/p1_lit_review.md) and the references are in [`../docs/literature/references.bib`](../docs/literature/references.bib).

The dataset was created by Mohanad Sarhan, Siamak Layeghy and Marius Portmann (University of Queensland).

## Ethics and scope

Public data only, flow records only, no packets, no live systems. See [`../ETHICS_AND_SCOPE.md`](../ETHICS_AND_SCOPE.md).