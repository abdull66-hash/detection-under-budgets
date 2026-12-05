# Regime and policy notes (Day 4)

Numbers: random forest, TTL dropped, mean over 5 seeds (see `results_summary.csv`). Budget = share of flows kept. The minimum budgets are on a 7-point grid: the smallest tested budget from which detection stays at or above 0.9.

## Regime (i) and regime (ii)
- For random forest, recall and campaign detection are almost the same in both regimes (differences at most 0.007). Policy D at 1%: recall 0.0949 and 0.0931, primary campaign detection 0.9358 and 0.9333. For LightGBM and logistic regression the differences at 1% and 5% budgets are at most 0.0091 (largest: LightGBM, stratified, campaigns at 5%: 0.8700 and 0.8609).
- False alarms per 100,000 benign flows at a 5% budget, regime (i) to regime (ii). Policy D: 190.7 to 96.6 (random forest), 199.3 to 102.4 (LightGBM), 322.9 to 297.7 (logistic regression). Uniform: 20.9 to 19.5, 21.9 to 16.9, 85.8 to 87.1. Stratified: 18.9 to 18.4, 19.5 to 14.9, 82.9 to 80.8. Host-keyed: 14.6 to 10.6, 15.7 to 8.0, 63.2 to 53.1. Policy D drops by about half for both tree models and by 8% for logistic regression. The other policies change by +1% to -24% (host-keyed -16% to -49%, on few alerts). Likely reason for policy D (not tested): it keeps benign flows that look like attacks, and a model trained on that sample learns to separate them.
- Carela-Español and Barlet-Ros found that training on sampled data helped a lot. Here it changes little. Possible reason (not tested): this dataset is easy to separate, even with few attack flows.

## Campaign detection
- Uniform sampling: observed campaign detection is within 0.02 of the value from the formula 1 - (1 - p * r)^n, averaged over the real campaign sizes (r = 0.9982, the recall with no sampling). Under uniform sampling, campaign detection is explained by the campaign sizes (median 87 flows, primary definition), not by the model.
- Example, primary definition: at a 1% budget uniform recall is 0.0103, but 54.7% of the campaigns are detected.

## Policy D (attack-aware)
- Smallest budget with 90% primary campaign detection, main split (split seed 0): policy D 1%, uniform 10%, stratified 10%, host-keyed 100%. Coarse: policy D 1%, uniform 5%, stratified 5%, host-keyed 50%. On two other random splits (seeds 1 and 2) policy D needs 5%, and the other three policies need the same budgets as on the main split (primary definition only).
- Recall at a 5% budget, main split: policy D 0.4747, uniform 0.0500. On splits 1 and 2: policy D 0.3358 and 0.3375, uniform 0.0495 and 0.0496. So policy D finds 9.5, 6.8 and 6.8 times more attacks than uniform.
- False alarms: at the same budget policy D raises more false alarms than uniform (190.7 against 20.9 per 100,000 benign flows at a 5% budget), and it finds about 9 times more attacks (recall 0.4747 against 0.0500). The precision of the flagged flows is the same: 0.912 for policy D, 0.908 for uniform and 0.912 for the full model at 5%. So policy D adds no false alarms per detection.
- Policy D at a 1% budget gives about the same recall and false alarms as uniform at 10% (recall 0.0949 against 0.0997, false alarms 37.8 against 40.9 per 100,000). The gain is fewer flows sent to the detector for the same detection, not better alerts.
- At a 50% budget policy D keeps 76% of the false alarms of the full model (303.4 of 398.0 per 100,000). Uniform keeps 50%.
- Stratified has higher precision at low budgets (0.948 at 1%, 0.927 at 5%). Likely reason (not tested): it adds attack flows from the attack-only strata without adding false alarms.
- These bullets: random forest, TTL dropped, regime (i), 5-seed means.
- Policy D uses labels: the scorer is trained with them. The scorer reads every flow, including the ones it drops, so policy D reduces what the detector receives, not what is looked at.
- Part of the gain may come from this dataset: the attacks use rare port and protocol combinations that the scorer can find. Stratified shows the same pattern at 0.1%.

## Stratified
- At 0.1%: primary campaign detection 0.2576 against 0.1070 for uniform, recall 0.0094 against 0.0010. At 1% the two are close (0.5753 and 0.5465). At 10% uniform is slightly higher (0.9588 and 0.9523). The gain is limited to the lowest budgets and comes from the attack-only strata.

## Host-keyed
- Only 293 host pairs exist. Recall is 0.0033 at 1% and 0.4368 at 50%. Primary campaign detection reaches 90% only at the full budget. Both regimes give the same campaign detection (0.0049 at 1%). The budgets are nominal: the realized rate differs from the budget.

## Limits
- 243 primary and 35 coarse campaigns in the test set. The test set and the campaigns are fixed, so the intervals show training and sampling randomness only.
- The models are near-perfect on full data, so recall under sampling is mostly set by how many attack flows are sampled.


## Host-keyed spread (100 hash seeds, one random forest, regime i)
- The test set has 286 host pairs. The mean recall over 100 hash seeds is close to uniform (0.0457 at 5%, 0.0968 at 10%, 0.4857 at 50%). The 5-seed mean of 0.4368 at 50% was within this spread, so it was chance.
- The spread is wide. Recall is 0 for 98% of the hash seeds at a 0.1% budget, 68% at 1%, 13% at 5% and 1% at 10%. At 10%, 95% of the hash seeds give recall between 0.0168 and 0.2065. At 50% they give 0.3366 to 0.6001.
- Realized rate: at a 0.1% budget it ranges from 0 to 0.0193, at 1% from 0 to 0.0585. The budget is nominal for this policy.
- Primary campaign detection is almost the same as recall, because the campaign key contains the same (source, destination) pair as the sampling key.
- Only one trained model (seed 0) was used, so the spread comes from the hash seed only.
- The host-keyed minimum budget for 90% campaign detection (primary 1.0, coarse 0.5) comes from the 5-seed run. The 100-hash-seed check covers only the primary definition.


## Other models (regime i, main run, 5-seed means)
- Recall and campaign detection at 1% and 5% budgets are about the same for logistic regression, random forest and LightGBM. Recall at 5%, uniform: 0.0499, 0.0500, 0.0500. Policy D: 0.4726, 0.4747, 0.4744.
- Logistic regression raises more false alarms: uniform at 5% gives 85.8 per 100,000 benign flows, against 20.9 for random forest and 21.9 for LightGBM.
- Keeping the TTL columns (random forest, regime i, 5% budget): recall differs by at most 0.0001 for all four policies (policy D 0.4747 without TTL and 0.4748 with TTL). False alarms differ by at most 1.5 per 100,000 benign flows (uniform 20.9 and 20.2, policy D 190.7 and 189.2). With no sampling recall is 0.9982 without and 0.9984 with the TTL columns. Other budgets were not compared.

## Recall for each attack class at a 5% budget (random forest, regime i)
- Uniform: 0.049 to 0.061 for every class. The highest is Worms (0.0612), with only 49 test flows.
- Policy D: Backdoor 0.931, Analysis 0.838, Worms 0.812, Fuzzers 0.645, DoS 0.611, Reconnaissance 0.586, Shellcode 0.464, Exploits 0.346, Generic 0.244.
- Policy D's gain is uneven. Generic and Exploits gain the least. The cause is not checked yet.
- With no sampling, recall is at least 0.990 for every class (lowest: Analysis, 0.9901).

## Lowest budgets (random forest, main run)
- At a 0.1% budget, uniform, stratified and policy D sample 714 to 717 flows. Host-keyed keeps 1,398 on average (nominal budget: 717).
- False alarms at 0.1%: uniform 0.17, stratified 0.23, policy D 2.88 per 100,000 benign flows, which is about 1, 2 and 20 flows. Results at 0.1% rest on very few false alarms.

## The attack-aware scorer (checked with inspect_scorer.py)
- The scorer is a depth-3 decision tree with 8 leaves. It is the same tree for seeds 0 to 4. It splits on 4 of the 5 listed fields: IN_PKTS (importance 0.593), L4_DST_PORT (0.294), TCP_FLAGS (0.085) and IN_BYTES (0.028). PROTOCOL is listed but never used.
- A flow's keep probability depends only on its leaf. At a 5% budget: leaf 3 is 1.0, leaf 11 is 0.861, leaf 10 is 0.056 and leaf 13 is 0.022.
- Leaf 3 (destination port <= 10, IN_BYTES <= 528, IN_PKTS <= 2.5) holds 3,602 test flows, 99.83% of them attacks (3,596 attack flows, 12.6% of the 28,516). Seven classes put 458 to 549 flows each into it: Analysis 536, Backdoor 481, DoS 532, Exploits 531, Fuzzers 549, Generic 509, Reconnaissance 458.
- Leaves 10 and 13 hold 685,949 of the 688,567 benign test flows (99.6%). They are 4.5% and 1.2% attacks.
- Per class, recall at a 5% budget follows the keep probabilities. Mean keep probability times recall without sampling is within 0.005 of the observed recall for 7 of 9 classes. Analysis is 0.0127 above (0.8250 expected, 0.8377 observed), cause not checked. Worms is 0.0343 above, with only 49 test flows, so chance can explain it.
- Generic (recall 0.244) and Exploits (0.346) gain little because 70% of the Generic flows (3,495 of 4,968) are in leaf 10 and 56% of the Exploits flows (5,332 of 9,465) are in leaf 13. These leaves are mostly benign. Backdoor and Analysis have 74% and 78% of their flows in leaf 3.
- A scorer that reads only 4 header fields cannot separate such attack flows from benign flows. A deeper scorer was not tested.


## Leaf 3 of the scorer (checked with inspect_leaf3.py)
- All 3,602 test flows in leaf 3 have destination port 0, IN_BYTES between 56 and 200 (median 200) and IN_PKTS 1 or 2. The protocol column holds many different IP protocol numbers (the most common is 1 with 72 flows, the next nine have 21 to 33 flows each).
- Of the 3,540 flows in the attack-only strata, 3,494 (98.7%) are in leaf 3. So the stratified gain at a 0.1% budget and part of policy D's gain come from the same group of flows. The cause is not known.
- Computed from the leaf tables: at a 5% budget policy D keeps about 13,560 attack flows. Leaf 3 gives about 3,596 (26%) and leaf 11 (port above 10, TCP flags up to 21, more than 6 incoming packets, 84% attacks) gives about 8,700 (64%). The expected recall from this is about 0.475 (observed 0.4747). So policy D finds two groups of header patterns, not one.


## Robustness checks (robustness.py and inspect_splits.py; random forest unless stated)

### Check 1: key for host-keyed sampling (100 hash seeds, test set of the main split)
- The test set has 38 source IPs (4 carry attacks) and 286 (source, destination) pairs (40 carry attacks).
- Share of hash seeds that keep no attack flow, source key against pair key: budget 1%: 0.94 and 0.68; 5%: 0.76 and 0.13; 10%: 0.65 and 0.01; 20%: 0.40 and 0.00; 50%: 0.08 and 0.00. For the source key this is close to (1 - budget)^4 (0.96, 0.81, 0.66, 0.41, 0.06).
- The mean share of attack flows kept is close to the budget for both keys (source key: 0.0153, 0.0638, 0.1153, 0.2009, 0.4591 at 1%, 5%, 10%, 20%, 50%). The source key is more all-or-nothing: at a 10% budget its realized rate ranges from 0 to 0.381 (pair key: 0.0449 to 0.2056).
- So the (source, destination) key, which differs from the source IP key in the brief, is the better choice here. The choice was made before this check, because only 4 source IPs carry attacks.

### Check 2: scorer without the destination port
- Policy D recall at budgets 1%, 5%, 10%: 0.0949, 0.4748, 0.5676 with the port and 0.0916, 0.4583, 0.5520 without it (96.5% of the recall at 5%). The smallest budget with 90% primary campaign detection is 1% for both.
- The tree without the port finds the low-port flows through PROTOCOL above 17 and IN_BYTES between 196 and 524 (a leaf with 1,078 attack flows and 4 benign flows in the scorer split). So the gain does not need the port field, but it still comes from the same group of flows.

### Check 3: whole host pairs held out (no sampling, 5 random group splits, 88 test pairs each)
- Random forest recall 0.9905 to 0.9982, LightGBM 0.9959 to 0.9971. Lowest class recall (classes with at least 20 test flows): 0.9643 (random forest, Backdoor, split 3). Campaigns detected: 1.0 in every split. False alarms per 100,000 benign flows: 319 to 594 (random forest).
- Only 9 to 17 of the 88 test pairs carry attacks (65 to 126 campaigns). The same 4 attacker source IPs are in train and test, so detection of unseen attackers is not tested.
- The near-perfect scores are not caused by the same host pair being in both train and test.

### Check 4: three random splits (split seeds 0, 1, 2, random forest, regime i, 5 seeds each)
- Same on all three splits: uniform reaches 90% primary campaign detection at a 10% budget, stratified at 10%, host-keyed at 100%. Stratified is above uniform at 0.1% (campaigns 0.2576, 0.2576, 0.2477 against 0.1070, 0.0938, 0.0963). Host-keyed recall at 5% is 0.0284, 0.0285, 0.0283.
- Policy D changes with the split. Recall at 5%: 0.4747, 0.3358, 0.3375. Recall at 1%: 0.0949, 0.0678, 0.0686. Campaigns at 1%: 0.9358, 0.7572, 0.7432. Smallest budget with 90% primary campaigns: 1%, 5%, 5%.
- Policy D is above uniform at budgets 0.1% to 10% in all splits, and above stratified at 1%, 5% and 10%. At a 0.1% budget its recall is below stratified in splits 1 and 2 (0.0066 and 0.0064 against 0.0094 and 0.0092), while its campaign detection is above (0.3350 and 0.3045 against 0.2576 and 0.2477).
- Split seed 0 was fixed on Day 1, before any sampling result. It is the best of the three splits for policy D, so the report gives the range over the three splits.

### Why policy D differs between splits (inspect_splits.py)
- The scorer is a depth-3 tree trained on 239,028 scorer-split flows. The three trees differ. In all three, a leaf with keep probability 1.0 holds about 3,540 to 3,600 attack flows (99.6% to 99.8% attacks). About 4,100 to 4,200 attack flows have a destination port of at most 10 in each test set.
- Split 0 has a leaf (port above 10, TCP flags up to 21.5, more than 6 incoming packets) with 84% attacks (11,988 test flows), which holds about 10,100 attack flows with keep probability 0.86 at a 5% budget.
- Splits 1 and 2 split on IN_BYTES (up to 127) first and have no such leaf. About 13,100 attack flows (46% of the 28,516) are in a mixed leaf (7.6% attacks, keep probability 0.086 at 5%).
- By my arithmetic from the leaf tables, about 48% of the attack flows are in leaves with keep probability below 0.1 at 5% in split 0, and about 70% in splits 1 and 2.
- Scorer recall at 0.5: 0.4995, 0.2931, 0.2936 (benign flagged 0.0029, 0.0003, 0.0003).
- Mean keep probability of the attack flows times a recall of about 0.998 without sampling matches the saved recall within 0.0009 at 1% and 5% budgets in all three splits.
- Why the trees differ is not tested. A depth limit of 3 allows only 8 leaves, so the result depends on which splits the scorer data prefers. A deeper scorer was not tested.