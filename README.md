# Hillstrom Email Marketing Experiment — Causal Effect Estimation and Business Decision Analysis

[简体中文](README.zh-CN.md) · English (this file)

A reproducible re-analysis of the public **MineThatData E-Mail Analytics And Data Mining Challenge** dataset
(Kevin Hillstrom, 2008): a randomized A/B/n e-mail experiment on 64,000 customers, analysed as an intent-to-treat
(ITT) problem with hypothesis testing, bootstrap uncertainty, prospective power planning, exploratory treatment-effect
heterogeneity, and a profit-based decision rule.

This is a **re-analysis of a historical public experiment**. No new experiment was run, no campaign was deployed,
and no machine-learning model was trained. Every number below is produced by the notebooks in this repository and
is reproducible with the commands in [Reproduction](#reproduction).

---

## 1. Business problem

A retailer can send a men's-merchandise e-mail, a women's-merchandise e-mail, or nothing. The questions a marketing
team actually asks are:

1. **Is sending an e-mail better than not sending one?** By how much, in visit rate, conversion rate and revenue per customer?
2. **Which e-mail is better?** Is the men's version worth its cost relative to the women's version?
3. **For whom?** Are new customers and existing customers, or different acquisition channels, affected differently?
4. **Is it worth the money?** Under plausible contribution margins and per-e-mail costs, does incremental profit stay positive?
5. **What would a future experiment need?** How large must a two-arm test be to detect a realistic lift?

Predicting *who will buy* is not the same as estimating *what the e-mail caused*. Everything here is framed as a
causal effect of random assignment, not as a purchase-propensity model.

## 2. Dataset and experimental design

| Item | Value |
|---|---|
| Source | MineThatData E-Mail Analytics And Data Mining Challenge, released 2008-03-20 |
| Unit | 64,000 customers who purchased within the previous twelve months |
| Assignment | 1/3 men's e-mail, 1/3 women's e-mail, 1/3 no e-mail (randomized) |
| Observation window | 14 days after the campaign |
| Realized groups | `No E-Mail` 21,306 · `Mens E-Mail` 21,307 · `Womens E-Mail` 21,387 |
| File | `data/hillstrom.csv`, 64,000 × 12, SHA-256 `0E5893329D8B93CEFECC571777672028290AB69865718020C78C7284F291AECE` |

The local file is byte-identical to the official 2008 download (verified by hash). Field roles, quality facts and
the licensing position are documented in [`data/README.md`](data/README.md); the raw CSV is **not** redistributed here.

Twelve columns: eight pre-treatment covariates (`recency`, `history_segment`, `history`, `mens`, `womens`,
`zip_code`, `newbie`, `channel`), one treatment assignment (`segment`) and three post-treatment outcomes
(`visit`, `conversion`, `spend`). `mens`/`womens` describe past purchase categories, not gender.

## 3. Analytical framework

```mermaid
flowchart LR
    A[Data contract<br/>64,000 x 12] --> B[Randomization diagnostics<br/>SRM chi-square, SMD, Love plot]
    B --> C[ITT effects<br/>3 comparisons x 3 outcomes]
    C --> D[Inference<br/>Z / Welch, 95% CIs, Bonferroni & Holm]
    C --> E[Bootstrap<br/>5,000 resamples, spend only]
    C --> F[Prospective design<br/>power, sample size, MDE]
    C --> G[Exploratory HTE<br/>newbie, channel, 12 interaction tests]
    C --> H[Business decision<br/>margin, cost, profit CI, policy]
```

Three fixed comparisons: **Mens − No**, **Womens − No**, **Mens − Womens**. Three outcomes: `visit`,
`conversion` (probability differences, reported in percentage points) and `spend` (USD per customer). That is
nine tests, treated as one pre-existing family for multiplicity correction.

Estimation is intentionally simple and auditable: independent-group mean differences with unpooled standard errors,
normal-approximation 95% intervals per estimate, a pooled two-proportion Z test for binary outcomes and Welch's
t test for spend, and Holm as the primary multiplicity correction (Bonferroni shown alongside). The library
cross-checks (statsmodels `proportions_ztest`, `multipletests`, SciPy `ttest_ind`) are run inside the notebooks.

## 4. Randomization diagnostics — no red flags, no proof

- Sample ratio mismatch: expected 21,333.33 per arm, χ² = 0.202531, df = 2, p = 0.903693 → no evidence of a
  sample-ratio problem.
- Pre-treatment balance: 18 encoded features × 3 pairwise comparisons = 54 standardized mean differences;
  **max |SMD| = 0.016899**, zero features at or above the 0.1 diagnostic threshold.

![Covariate balance](figures/covariate_balance.png)

SRM p > 0.05 and balanced covariates are consistent with successful randomization; they do not prove it, and they
do not validate the identification assumptions (consistency, no interference, no unmeasured confounding).

## 5. Overall effects (ITT)

Binary effects are probability differences (percentage points); `spend` is USD per customer. Intervals are
**per-estimate 95% CIs, not simultaneous intervals**.

| Comparison | Outcome | Effect | 95% CI | Relative lift | p (raw) |
|---|---|---:|---|---:|---:|
| Mens − No | visit | +7.66 pp | [6.995, 8.323] | +72.14% | 5.7e-112 |
| Mens − No | conversion | +0.681 pp | [0.500, 0.861] | +118.84% | 1.5e-13 |
| Mens − No | spend | +$0.7698 | [$0.4851, $1.0545] | +117.93% | 1.2e-07 |
| Womens − No | visit | +4.52 pp | [3.889, 5.157] | +42.61% | 3.2e-44 |
| Womens − No | conversion | +0.311 pp | [0.150, 0.472] | +54.33% | 1.6e-04 |
| Womens − No | spend | +$0.4244 | [$0.1690, $0.6799] | +65.02% | 1.1e-03 |
| Mens − Womens | visit | +3.14 pp | [2.429, 3.843] | +17.16% | 3.8e-18 |
| Mens − Womens | conversion | +0.369 pp | [0.174, 0.564] | +29.48% | 2.1e-04 |
| Mens − Womens | spend | +$0.3454 | [$0.0326, $0.6583] | +24.28% | 3.0e-02 |

Per 1,000 customers, the men's e-mail relative to no e-mail corresponds to about **+76.6 visiting customers,
+6.8 converting customers and +$769.83** in two-week spend. These are ITT effects of assignment, not guarantees
for any individual customer, and not profit.

![Treatment effects](figures/treatment_effects.png)

**Multiplicity.** Unadjusted: 9/9 tests reject at α = 0.05. Bonferroni: 8/9 (the Mens − Womens spend effect,
p = 0.0305, becomes 0.2742). Holm: 9/9. Holm controls the family-wise error rate for these nine tests only; it does
not make the nine intervals simultaneous.

**Bootstrap check (spend only, 5,000 within-arm resamples, seed 42).**

| Comparison | Bootstrap mean | Bootstrap SE | Percentile 95% CI | SE ratio vs analytic |
|---|---:|---:|---|---:|
| Mens − No | 0.771365 | 0.144416 | [0.495660, 1.057765] | 0.9943 |
| Womens − No | 0.427248 | 0.130774 | [0.171171, 0.688195] | 1.0034 |
| Mens − Womens | 0.344116 | 0.158756 | [0.033223, 0.657971] | 0.9946 |

All three percentile intervals exclude zero, in line with the analytic intervals. The bootstrap re-uses the same
resampled group means across the three comparisons, so the algebra Mens − No − (Womens − No) = Mens − Womens holds
exactly. Bootstrap bias of order 0.001–0.003 is simulation noise at B = 5,000, not a validated bias correction.

![Bootstrap distributions](figures/bootstrap_distribution.png)

## 6. Prospective experiment design

Using the observed control conversion rate p₀ = 122 / 21,306 = 0.0057261, a target absolute lift of 0.2 pp,
α = 0.05 and 80% power (balanced two-proportion Z test, normal approximation):

| Quantity | Result |
|---|---:|
| Required n per group | 26,218 |
| Total n (two arms) | 52,436 |
| Power at the historical 21,306 per group | 71.42% |
| MDE at 21,306 per group | 0.2238 pp (39.08% of baseline) |
| Power at n = 26,217 / 26,218 | 0.7999950 / 0.8000099 |
| n per group with Bonferroni α = 0.05/9 | 43,641 (total 87,282) |
| Spend planning, lift $0.25 / $0.50 / $1.00 | 56,449 / 14,113 / 3,529 per group |

The historical two-week experiment was well powered for the observed effects but only ~71% powered for a 0.2 pp
lift. The Bonferroni row is a conservative single-test planning threshold, not a joint 80% guarantee for a
nine-test family. The spend rows are large-sample normal approximations, not exact Welch power.

![Power curves](figures/power_curves.png)

## 7. Heterogeneity — exploratory only

Two pre-treatment subgrouping variables were examined: `newbie` (existing vs new customers) and `channel`. The
subgroup tables have 18 and 27 rows respectively. The heterogeneity family is twelve interaction tests
(3 for `newbie`, 9 for `channel`), all on the Mens − No comparison, corrected together with Holm.

| Outcome | CATE, existing | CATE, new | New − Existing | SE | p |
|---|---:|---:|---:|---:|---:|
| visit | 7.783 pp | 7.531 pp | −0.253 pp | 0.675 pp | 0.708 |
| conversion | 0.621 pp | 0.740 pp | +0.119 pp | 0.184 pp | 0.519 |
| spend | $0.5780 | $0.9600 | +$0.3821 | $0.2907 | 0.189 |

Mens − No spend CATE by channel: Multichannel $1.2091, Phone $0.5641, Web $0.8504.

**No interaction test is significant**: 0 of 12 raw, 0 of 12 after Holm (smallest raw p ≈ 0.1537, all Holm-adjusted
p = 1.0). The correct reading is "this data does not provide evidence of heterogeneity at these subgroupings",
not "the effects are equal", and certainly not "new customers are the proven target".

![Heterogeneous effects](figures/heterogeneous_effects.png)

Subgroup comparisons test the *difference* in CATEs using an approximately independent standard error for disjoint
groups; they do not compare separate significance stars. Post-treatment variables (`visit`, `conversion`, `spend`)
are rejected as subgrouping variables to avoid conditioning on a mediator/collider.

## 8. Economics and decision rules

Assumptions (business inputs, not estimated from data): contribution margin m = 30% of spend, no-e-mail cost $0.00,
both e-mail costs $0.10 per customer; a high-cost scenario uses $0.20. Incremental profit per customer is
m × Spend ATE − incremental cost; ROI is profit divided by a *positive* incremental cost.

| Comparison | Incremental cost | Incremental profit | Profit SE | 95% profit CI | Break-even cost | ROI |
|---|---:|---:|---:|---|---:|---:|
| Mens − No | $0.10 | $0.130948 | $0.043574 | [0.045545, 0.216352] | $0.230948 | 1.3095 |
| Womens − No | $0.10 | $0.027324 | $0.039100 | [−0.049311, 0.103958] | $0.127324 | 0.2732 |
| Mens − Womens | $0.00 | $0.103624 | $0.047885 | [0.009771, 0.197478] | $0.103624 | n/a |

At $0.10 per e-mail, the men's e-mail earns roughly **$0.13 per customer** of estimated incremental profit with a
per-estimate interval entirely above zero; the women's e-mail interval includes zero. Scaled to 10,000 customers
that is about **$1,309** of *estimated* profit, not realized profit; an ROI of 1.3095 means 131% return on the
e-mail cost under the assumed margin, not a 131% business return.

![Profit sensitivity](figures/profit_sensitivity.png)

Subgroup-level profit under the same assumptions: existing customers Mens +$0.0734, Womens −$0.0658; new
customers Mens +$0.1880, Womens +$0.1197.

Candidate policies (reference = no e-mail):

| Scenario | Existing customers | New customers |
|---|---|---|
| $0.10 cost, ExpectedProfit | Mens | Mens |
| $0.10 cost, Conservative (profit CI lower bound > 0) | No e-mail | Mens |
| $0.20 cost, ExpectedProfit | No e-mail | Mens |

Weighting by subgroup shares (existing 0.49775, new 0.50225) the in-sample plug-in value of the ExpectedProfit
policy is **$0.130956** per customer. This equals the pooled Mens − No profit of $0.130948 to rounding: in the base
case the "segmented" policy is the *same action* as mailing everyone the men's e-mail. It is an in-sample plug-in
estimate, not a validated uplift, and the numbers above do not show that segmentation improves profit.

## 9. Limitations

- **Internal validity** relies on random assignment, consistency, no interference and no differential attrition.
  Balance checks are diagnostics, not proofs.
- **External validity**: one retailer, one 14-day window, 2008 catalogue-mail era behaviour. Channel mix and
  deliverability today differ.
- **Outcome measurement**: `visit` and `conversion` are binary and low-frequency; `spend` is heavily zero-inflated
  with a long right tail, which is why Welch and bootstrap intervals are reported rather than relying on normality.
- **No customer identifier**: 6,562 identical rows cannot be de-duplicated; they are retained and treated as
  distinct customers.
- **Economic inputs are assumptions**: margin 30% and $0.10 cost drive the profit ranking; the sensitivity and
  heatmap show where conclusions flip.
- **Selection optimism**: the subgroup policy was chosen *and* evaluated on the same data (in-sample plug-in),
  and the best-looking CATE is not a proven segment. Holm controls the FWER of a specified family; it does not
  remove the optimism of picking the maximum effect and then claiming it as a strategy value.

## 10. Next experiment

Fix the candidate strategies *before* data collection and run a genuinely independent randomized test comparing
(1) no e-mail, (2) men's e-mail for everyone, (3) a pre-specified segmented policy, powered on the profit
difference the business cares about at real costs. Do not keep searching this same dataset for a better segment
and then report it as validated. The two-arm conversion sample sizes in §6 are not directly reusable for such a
three-arm policy test.

## 11. Project structure

```text
hillstrom-ab-testing/
├── README.md                 # English entry point (this file)
├── README.zh-CN.md           # full Chinese counterpart
├── pyproject.toml            # package metadata and dependencies
├── requirements-lock.txt     # exact versions verified for this delivery
├── .gitignore
├── data/
│   ├── README.md             # provenance, schema, hash, licensing
│   └── hillstrom.csv         # local only, not redistributed
├── notebooks/
│   ├── 01_experiment_overview.ipynb   # data contract, randomization simulation, SRM, SMD, Love plot
│   ├── 02_treatment_effects.ipynb     # 9 ITT effects, CIs, Z/Welch, Bonferroni/Holm, bootstrap
│   ├── 03_experiment_design.ipynb     # prospective power, sample size, MDE, spend planning
│   ├── 04_heterogeneity.ipynb         # newbie/channel CATEs, 12 interaction tests, Holm
│   └── 05_business_decision.ipynb     # profit, ROI, sensitivity, heatmap, candidate policies
├── src/hillstrom/
│   ├── config.py         # fixed columns, groups, comparison directions
│   ├── data.py           # loading and data-contract validation
│   ├── effects.py        # group summaries and pairwise effects
│   ├── inference.py      # CIs, Z test, Welch t, Bonferroni/Holm
│   ├── bootstrap.py      # within-arm bootstrap of spend effects
│   ├── power.py          # power, required n, MDE (proportions and means)
│   ├── heterogeneity.py  # subgroup CATEs and interaction tests
│   └── business.py       # profit translation and policy selection
├── tests/                # 33 unit tests (5 files)
├── figures/              # six core figures + profit/cost heatmap
└── docs/
    ├── project_report.md              # full research and business report
    └── delivery_acceptance_report.md  # A01–A12 acceptance evidence
```

## Reproduction

Requirements: Python ≥ 3.10 (verified here on Python 3.14.6, Windows 11). The exact verified versions are in
`requirements-lock.txt`; `pyproject.toml` declares the same packages without pins.

```powershell
# 1. Get the data (not redistributed with this repo) and place it at data/hillstrom.csv
#    Official file:
#    http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv

# 2. Create an isolated environment
python -m venv .venv
$py = (Resolve-Path '.venv/Scripts/python.exe').Path
& $py -m pip install --upgrade pip
& $py -m pip install -e ".[dev]"

# 3. Run the tests (33 expected)
& $py -m pytest tests/ -q

# 4. Register a kernel and execute every notebook from a clean kernel
& $py -m ipykernel install --user --name hillstrom --display-name "Python (hillstrom)"
Push-Location notebooks
foreach ($nb in @('01_experiment_overview','02_treatment_effects','03_experiment_design','04_heterogeneity','05_business_decision')) {
    & $py -m jupyter nbconvert --to notebook --execute "$nb.ipynb" `
        --ExecutePreprocessor.kernel_name=hillstrom --ExecutePreprocessor.timeout=600 --output "$nb.ipynb"
}
Pop-Location
```

In JupyterLab/VS Code you can instead open each notebook, select the environment's kernel and use
*Restart Kernel and Run All*. Each notebook must run independently; they all read `../data/hillstrom.csv`
relative to `notebooks/` and write figures to `../figures/`.

Using the lock file instead of the unpinned dependencies:

```powershell
& $py -m pip install -r requirements-lock.txt
& $py -m pip install -e . --no-deps
```

`requirements-lock.txt` is a Windows/Python 3.14 `pip freeze` snapshot, and installing from it was verified in a
separate clean environment (`pip check` clean, 33 tests passed). On other platforms or Python versions prefer
`pip install -e ".[dev]"` and expect equivalent (not byte-identical) versions.

## Testing

```text
$ python -m pytest tests/ -v
33 passed in 2.59s
```

| File | Tests | Covers |
|---|---:|---|
| `test_inference.py` | 11 | two-proportion Z, Welch t, invalid inputs, Bonferroni, Holm ordering |
| `test_bootstrap.py` | 6 | constant samples, seed reproducibility, invalid samples, comparison algebra |
| `test_power.py` | 5 | null power, monotonicity in n, minimal integer n, MDE inversion, mean-sample-size scaling |
| `test_heterogeneity.py` | 4 | subgroup ATE / 18 rows, interaction difference and SE, rejecting post-treatment and identical subgroups |
| `test_business.py` | 7 | incremental profit, SE/CI, ROI, zero incremental cost, policy selection, conservative rule, multi-treatment choice |

Verified on 2026-12-12 with Python 3.14.6, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, statsmodels 0.15.0,
pytest 9.2.0. Full evidence, including notebook execution timings and a numerical reconciliation against the
reference values, is in [`docs/delivery_acceptance_report.md`](docs/delivery_acceptance_report.md).

## Data source, references and licensing

- Dataset: Kevin Hillstrom, *The MineThatData E-Mail Analytics And Data Mining Challenge* (2008-03-20).
  <https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html>
- File: `Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv` (same URL host).
- Methods used and cross-checked: `statsmodels.stats.proportion.power_proportions_2indep`,
  `statsmodels.stats.proportion.proportions_ztest`, `statsmodels.stats.multitest.multipletests`,
  `scipy.stats.ttest_ind`, `scipy.optimize.brentq`.
- The original release page states no explicit data license. The raw CSV is therefore not redistributed here;
  see [`data/README.md`](data/README.md). Code licensing is a separate decision and no code license is granted
  by this README.

Full research write-up: [`docs/project_report.md`](docs/project_report.md).
