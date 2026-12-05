# Detection under budgets

Constrained detection: what happens to attack detection when you can monitor, store or compute only a limited amount, and when an attacker has a limited budget? Three small studies on public datasets, with fixed seeds, confidence intervals and a one-command reproduction.

| Project | Question | Status |
|---|---|---|
| [1. Monitoring budget](p1_monitoring_budget/) | How much ML intrusion detection survives when only a fraction of the flows can be monitored? | Experiments and checks done, report in progress |
| 2. Compression budget | Which anomaly types stay detectable when time series are compressed under a size limit? | Planned |
| 3. Attacker budget | How much does a limited-budget evasion attack degrade a detector that runs under a sampling budget? | Planned |

## Project 1 in one figure

![Campaign-level detection vs budget](p1_monitoring_budget/results/fig2_campaign_vs_budget.png)

At a 1% budget, uniform sampling detects 0.5465 of the attack campaigns while flow-level recall is 0.0103, and an attack-aware sampler that uses labels detects 0.9358 on the main split. Details, limitations and the other figures: [`p1_monitoring_budget/README.md`](p1_monitoring_budget/README.md).

## Reproduce

Python 3.12.3. From the repository folder:

```
python -m venv .venv
.venv\Scripts\Activate.ps1          (macOS and Linux: source .venv/bin/activate)
pip install -r requirements.txt
python run_all.py --quick
python run_all.py
```

The dataset is not in the repository. [`data/README.md`](data/README.md) says how to download it, and `python data/download.py` checks it.

## Layout

- `common/`: shared code (seeds, metrics, plotting, file helpers) with tests
- `data/`: download notes, checksums and the check script (no data files)
- `docs/literature/`: literature reviews and `references.bib`
- `docs/daily_log.md`: short daily log
- `p1_monitoring_budget/`: Project 1 (code in `src/`, tests in `tests/`, settings in `configs/`, results in `results/`)

## Licence, citation and ethics

Code: MIT, see [`LICENSE`](LICENSE). The dataset has its own terms: [`data/README.md`](data/README.md). How to cite: [`CITATION.cff`](CITATION.cff). Scope and ethics: [`ETHICS_AND_SCOPE.md`](ETHICS_AND_SCOPE.md).