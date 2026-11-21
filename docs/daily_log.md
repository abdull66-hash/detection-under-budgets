# Daily log

## Project 1, Day 0
- Did: I created the repo, folder skeleton, virtual environment and .gitignore.
- Did: I wrote common/seed.py, metrics.py, plotting.py and io.py, each with unit tests.
- Result: all 10 unit tests pass with pytest.
- Did: I committed and pushed Day 0 to GitHub, and the skeleton is visible there.
- Next: I will start Project 1, Day 1 (literature review and data).


## Project 1, Day 1
- Did: I downloaded NF-UNSW-NB15-v2, checked its SHA1 against the official value, and wrote the EDA notebook (class balance, duplicates, feature distributions). There is no timestamp column.
- Found: only 4 source IPs send attacks. MAX_TTL and MIN_TTL almost perfectly separate attacks from benign flows, so the main runs drop them. At least 25% of attack flows return 0 bytes. Flow duration is 0 for most flows.
- Did: I read 14 papers, wrote the literature review and references.bib, and set up p1.yaml.
- Next: Day 2. Write preprocess.py, split the data, train the baseline models, and run the TTL and label checks.


## Project 1, Day 2
- Did: I wrote preprocess.py (clean data, feature lists, stratified split into train, scorer and test) and models.py (logistic regression, random forest, LightGBM). I added 4 split tests. All 14 tests pass.
- Did: I trained the baselines on the full data with 5 seeds, for the main run (TTL dropped) and the sensitivity run (TTL kept). Random forest recall is 0.9982 and false positive rate is 0.0040. Dropping TTL changes the tree models very little.
- Found: 38% of attack flows return zero bytes, and more than 80% in Analysis, Backdoor and Generic. Flow duration is 0 ms for most flows. Removing MIN_IP_PKT_LEN or DNS_TTL_ANSWER changed recall by at most 0.0003, so both stay in.
- Next: Day 3. Write sampling.py with uniform, host-keyed and stratified policies, add unit tests, and run regime (i) across the budgets and seeds.


## Project 1, Day 3
- Did: I wrote sampling.py (uniform, host-keyed, stratified) with 11 tests. All 25 tests pass. I ran regime (i) for 3 policies, 7 budgets and 5 seeds (630 rows in regime1_raw.csv).
- Found: uniform recall matches budget times full recall, as expected. Stratified is about 9 times better than uniform at 0.1% because 249 of 261 strata hold only attacks (a property of this dataset). Host-keyed has wide intervals, and at 0.1% it keeps no attack flows.
- Failed: a floor of 5 flows per stratum used more than the 0.1% budget, so I changed it to 1. I checked the realized rate of every policy before running.
- Next: Day 4. Write the attack-aware two-stage sampler, run regime (ii), build the campaigns and measure campaign-level detection.


## Project 1, Day 4
- Did: I wrote policy D (the attack-aware two-stage sampler) and campaign detection, both with tests (37 tests pass). I ran regime (i) with 4 policies and regime (ii) (train and test on sampled data). I made the tables with 95% intervals and the smallest budget for 90% campaign detection.
- Found: policy D reaches 90% campaign detection at a 1% budget, uniform and stratified at 10%, host-keyed only at 100%. Uniform campaign detection matches the formula from campaign sizes within 0.02. Regime (ii) changes recall and campaign detection by at most 0.007 for random forest and 0.0091 for the other two models. Policy D has a higher false positive rate than uniform at the same budget (0.0019 against 0.0002 at 5%).
- Failed: my time estimates for the long runs were too low twice. The floor of 5 flows per stratum used more than the 0.1% budget, so I changed it to 1. I first thought campaign detection is always above recall, but host-keyed at 5% showed it is not.
- Next: Day 5. Final figures (recall vs budget, campaign detection vs budget, policy comparison, minimum budget), the host-keyed spread with many mask seeds, and the report draft.
- Correction (Day 5): the Day 4 note said policy D has a false positive rate cost. At the same budget it raises more false alarms, but it also finds about 9 times more attacks, and its precision matches uniform (0.912 and 0.908 at 5%). There is no extra cost per detection.


## Project 1, Day 5 (continued)
- Did: I made figures 1 to 3, the summary table, the captions and the scorer checks. I ran four robustness checks (source-IP key, scorer without the port, whole host pairs held out, three random splits).
- Found: uniform, stratified and host-keyed results are the same on three splits. Policy D is lower on splits 1 and 2 (recall at 5%: 0.4747, 0.3358, 0.3375) because the depth-3 scorer tree differs. It reaches 90% campaign detection at a 1% budget on split 0 and at 5% on splits 1 and 2.
- Failed: I said policy D reaches 90% at ten times lower budgets. That holds for the main split only (2 to 10 times across the three splits).
- Next: fill in LICENSE, CITATION.cff, ETHICS_AND_SCOPE.md and the root README, write run_all.py, then REPORT.md and the clean-clone test.