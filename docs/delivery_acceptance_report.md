# Delivery Acceptance Report

**Project:** Hillstrom Email Marketing Experiment — Causal Effect Estimation and Business Decision Analysis
**Report date:** 2026-12-12
**Scope:** Week 5–6, Lessons 1–12 — engineering delivery, independent reproduction, bilingual documentation, GitHub preparation.

---

## 1. Execution environment and scope

| Item | Actual value |
|---|---|
| Date | 2026-12-12 (UTC+08:00) |
| OS | Windows 11 (desktop session; account name withheld) |
| Base interpreter | Python 3.14.6 (CPython, 64-bit, Windows) |
| Verification interpreter | `<repo>\.venv-verify\Scripts\python.exe`, Python 3.14.6 (clean venv, `include-system-site-packages = false`) |
| Core libraries | numpy 2.5.5, pandas 3.1.2, scipy 1.18.1, statsmodels 0.15.0, matplotlib 3.11.2, seaborn 0.13.2, pytest 9.2.0, nbconvert 7.18.0, ipykernel 7.4.0 |
| Repository path | `<repo>` = the `hillstrom-ab-testing` working copy (absolute path withheld from the published copy) |
| Git status | **Not a Git repository** at start of delivery (`git rev-parse` → fatal: not a git repository); no remote configured; no commits exist |
| Dataset | `data/hillstrom.csv`, 64,000 × 12, 3,964,977 bytes, SHA-256 `0E5893329D8B93CEFECC571777672028290AB69865718020C78C7284F291AECE` |
| Data distribution | Raw CSV **not** redistributed; local only (see `data/README.md`) |
| Protected user material | Original notebooks backed up before any edit to `%TEMP%\hillstrom_nb_backup_20261212_142450\`; empty `README.md` / `.gitignore` placeholders kept (content filled, not replaced by a different file) |

**Pre-flight findings.** The repository contained `pyproject.toml`, `README.md` (0 bytes), `.gitignore`
(0 bytes), `data/hillstrom.csv`, five notebooks, `src/hillstrom/` (8 modules) and `tests/` (5 files, 33 tests).
No `figures/`, no `docs/`, no `README.zh-CN.md`, no lock file. `pyproject.toml` did not declare `seaborn`
(used by notebook 05) nor `nbclient`/`nbconvert`.

## 2. Changes made

| File | Change | Reason | Effect on research results |
|---|---|---|---|
| `pyproject.toml` | Added `seaborn` to `dependencies`; added `nbclient`, `nbconvert` to `dev` extras | Notebook 05 imports seaborn; execution uses nbconvert | None (dependency declaration only) |
| `.gitignore` | Filled the empty file with env/pycache/data/notebook-temp rules | Prevent publishing the raw CSV, the verify venv and `.venv-verify` copies | None |
| `README.md` | Written from the empty placeholder (English default entry) | Required deliverable A09 | None |
| `README.zh-CN.md` | New file, full Chinese counterpart | Required deliverable A09 | None |
| `data/README.md` | New file: provenance, schema, hash, licensing position | Required deliverable; A11 data/licence review | None |
| `requirements-lock.txt` | New file: `pip freeze` from the clean verify venv, editable line removed, header added | A01 environment record | None |
| `notebooks/01_experiment_overview.ipynb` | Removed the duplicated in-notebook `COVARIATE_COLUMNS`/`TREATMENT_COLUMN`/`OUTCOME_COLUMNS` config cell; removed redundant manual `str.strip().lower()` after `load_experiment_data`; reused `EXPECTED_COLUMNS`; replaced `display(df.head())` with a schema/role table; replaced the full 64,000 × 18 dummy-matrix dump with shape + dtype counts; added `FIGURE_DIR` and saved `covariate_balance.png`; explicit colour-blind-friendly palette | Reuse existing modules (no duplicated config), avoid publishing row-level customer records, export core figure | Diagnostics unchanged: SRM χ² 0.202531, p 0.903693, max abs SMD 0.016899, 0 features ≥ 0.1 — identical to the pre-change values |
| `notebooks/02_treatment_effects.ipynb` | Added `FIGURE_DIR`; saved `treatment_effects.png` and `bootstrap_distribution.png`; dropped a trailing empty code cell | Figure export (A08) | None — all 9 effects, CIs, corrections and bootstrap values unchanged |
| `notebooks/03_experiment_design.ipynb` | Added `FIGURE_DIR`; saved `power_curves.png`; dropped two trailing empty code cells | Figure export (A08) | None. (Legend already read `Effect = … pp`, and the spend-planning SDs already came from `outcome_summary`; no further change needed) |
| `notebooks/04_heterogeneity.ipynb` | Added `FIGURE_DIR`; saved `heterogeneous_effects.png`; added a footnote in the figure that intervals are per-estimate 95% CIs and that visual overlap is not a formal interaction test; dropped a trailing empty code cell | Figure export + honest caption (A08) | None — 18/27 row tables and 12 interaction tests unchanged |
| `notebooks/05_business_decision.ipynb` | Added `FIGURE_DIR`; saved `profit_sensitivity.png` and `profit_sensitivity_heatmap.png`; added the assumed margin to the cost-sensitivity title and a "per-comparison 95% CI" note; dropped a trailing empty code cell | Figure export + assumption labelling (A08) | None — profit table, ROI, sensitivity grid, policies and plug-in value unchanged |
| `figures/covariate_balance.png`, `treatment_effects.png`, `bootstrap_distribution.png`, `power_curves.png`, `heterogeneous_effects.png`, `profit_sensitivity.png`, `profit_sensitivity_heatmap.png` | New, generated by the executed notebooks at 300 dpi | A08 | None |
| `docs/project_report.md` | New research/business report (RQ1–RQ6, limitations, next experiment, reproducibility) | A10 | None |
| `docs/delivery_acceptance_report.md` | This file | A11/A12 | None |
| `src/hillstrom/**` | **No change** | Code already correct for the fixed analysis design | None |
| `tests/**` | **No change** | 33 tests already present and passing; `test_heterogeneity.py` already used the `compare_subgroups` alias and contained `test_subgroup_effects` | None |

Statistical design was **not** modified: comparison directions, outcome definitions, seeds (42), resample counts
(5,000), the nine-test family, the twelve-test exploratory family, `α = 0.05`, the SMD diagnostic threshold (0.1),
margin (30%) and costs ($0.00 / $0.10 / $0.20) are exactly as they were.

## 3. Test and notebook execution

### 3.1 Environment installation (A01)

```powershell
python -m venv .venv-verify
.\.venv-verify\Scripts\python.exe -m pip install --upgrade pip        # pip 26.3.1
.\.venv-verify\Scripts\python.exe -m pip install -e ".[dev]"         # succeeded
.\.venv-verify\Scripts\python.exe -m pip check                       # No broken requirements found.
.\.venv-verify\Scripts\python.exe -c "import hillstrom; print(hillstrom.__file__)"
# -> <repo>\src\hillstrom\__init__.py
```

`pip check` exit code 0. The imported package resolves to this repository's `src/` tree, not to a global copy.

**Lock-file re-validation.** A second clean venv (`.venv-locktest`) was created and installed **from the lock file only**:

```powershell
python -m venv .venv-locktest
.venv-locktest\Scripts\python.exe -m pip install -r requirements-lock.txt   # 114 pins, succeeded
.venv-locktest\Scripts\python.exe -m pip check                              # No broken requirements found.
.venv-locktest\Scripts\python.exe -m pip install -e . --no-deps              # hillstrom-ab-testing 0.1.0
.venv-locktest\Scripts\python.exe -m pytest tests/ -q                       # 33 passed, 7 warnings in 11.26s
```

The lock file therefore reproduces the environment and the test result on this platform without the unpinned
resolution step. The temporary environment was removed afterwards.

### 3.2 Unit tests (A04)

```text
$ python -m pytest tests/ --collect-only -q
33 tests collected in 2.26s

$ python -m pytest tests/ -v
33 passed, 7 warnings in 2.59s     (exit code 0)
```

| File | Tests | Result |
|---|---:|---|
| `test_bootstrap.py` | 6 | 6 passed |
| `test_business.py` | 7 | 7 passed |
| `test_heterogeneity.py` | 4 | 4 passed |
| `test_inference.py` | 11 | 11 passed |
| `test_power.py` | 5 | 5 passed |
| **Total** | **33** | **33 passed, 0 failed, 0 skipped, 0 xfail, 0 error** |

Warnings (not failures): 7 × `Pandas4Warning` for the legacy `verify_integrity` keyword of `DataFrame.set_index`
in `effects.py:41` and `heterogeneity.py:112`. Behaviour is unchanged on pandas 3.1.2; the keyword is only
deprecated. No assertion was relaxed, no test removed, no expected value edited.

### 3.3 Notebook execution (A05)

Kernel `hillstrom-delivery-verify` installed from the verify venv; it reports
`sys.executable = <repo>\.venv-verify\Scripts\python.exe` and `hillstrom` from `<repo>\src\hillstrom\__init__.py`
(verified with an `nbclient` probe). Each notebook was executed from its first to its last cell with a fresh kernel,
output saved, no `--allow-errors`, `--ExecutePreprocessor.timeout=600`.

```powershell
cd notebooks
python -m jupyter nbconvert --to notebook --execute <name>.ipynb `
    --ExecutePreprocessor.kernel_name=hillstrom-delivery-verify `
    --ExecutePreprocessor.timeout=600 --output <name>.ipynb
```

| Notebook | Exit code | Duration | Code cells | Executed | Errors | Figures | Notes |
|---|---:|---:|---:|---:|---:|---:|---|
| `01_experiment_overview.ipynb` | 0 | 11.1 s | 26 | 26 | 0 | 2 | SRM, SMD, simulation, Love Plot |
| `02_treatment_effects.ipynb` | 0 | 15.1 s | 27 | 27 | 0 | 3 | incl. 5,000 × 3 bootstrap |
| `03_experiment_design.ipynb` | 0 | 9.4 s | 8 | 8 | 0 | 1 | power / n / MDE / spend planning |
| `04_heterogeneity.ipynb` | 0 | 9.2 s | 9 | 9 | 0 | 1 | 18 + 27 CATE rows, 12 interactions |
| `05_business_decision.ipynb` | 0 | 10.6 s | 12 | 12 | 0 | 2 | profit, sensitivity, heatmap, policies |

Programmatic checks on the saved files: zero outputs with `output_type == "error"`, zero non-empty code cells without
an `execution_count`, execution counts strictly increasing 1..N, image outputs present as listed.
Kernel-only warnings: `RuntimeWarning` about the Proactor event loop / zmq selector (Windows asyncio) and an
`IPKernelApp` TCP-encryption notice; both are environment warnings, not notebook errors.
A first batch run (12.2 / 18.2 / 9.3 / 9.6 / 10.9 s) produced the same results; the timed run above replaced it and
was re-checked, so the saved notebooks correspond to the reported timings.

## 4. Numerical reconciliation

Historical references are the values recorded in the delivery guide (from earlier saved notebook output). Actual
values were recomputed on 2026-12-12 with the original CSV and the final code. Tolerance for the decimals below: 1e-6.

| Metric | Historical reference | Actual value | Difference | Status |
|---|---|---|---|---|
| Shape | 64,000 × 12 | 64,000 × 12 | exact | match |
| Missing values | 0 | 0 | exact | match |
| Duplicated rows | 6,562 | 6,562 | exact | match |
| Group sizes | 21,306 / 21,307 / 21,387 | 21,306 / 21,307 / 21,387 | exact | match |
| SRM expected per arm | 21,333.3333 | 21,333.33333 | 0 | match |
| SRM χ², df, p | 0.20253125, 2, 0.90369295756 | 0.20253125, 2, 0.90369295756 | 0 | match |
| SMD records / max abs / ≥0.1 | 54 / 0.016899120366 / 0 | 54 / 0.016899120366 / 0 | 0 | match |
| Group spends (total, mean, SD) | 13,908.33 / 0.652789 / 11.588200 · 30,311.69 / 1.422617 / 17.754205 · 23,038.11 / 1.077202 / 15.116106 | identical | 0 | match |
| 9 ATE / SE / CI values | guide §5.2 table | identical to 6 dp (e.g. M−C visit 0.0765896, SE 0.00338589, CI 0.069953–0.083226) | < 1e-9 | match |
| Significant counts raw / Bonferroni / Holm | 9 / 8 / 9 | 9 / 8 / 9 | exact | match |
| Bonferroni non-rejection | M−W spend (0.0305 → 0.2742) | M−W spend (0.0304687 → 0.274218) | 0 | match |
| Bootstrap mean / SE / bias / CI (3 rows) | 0.771365 / 0.144416 / 0.001538 / [0.495660, 1.057765] etc. | 0.771365 / 0.144416 / 0.001538 / [0.495660, 1.057765]; 0.427248 / 0.130774 / 0.002836 / [0.171171, 0.688195]; 0.344116 / 0.158756 / −0.001299 / [0.033223, 0.657971] | ≤ 1e-6 | match (same seed and RNG order) |
| Bootstrap SE ratios | 0.994282 / 1.003382 / 0.994600 | 0.994282 / 1.003382 / 0.994600 | 0 | match |
| p₀ | 0.005726086548390125 | 0.005726086548390125 | 0 | match |
| Required n per group / total | 26,218 / 52,436 | 26,218 / 52,436 | exact | match |
| Power at 21,306 | 0.714169032523395 | 0.714169032523395 | 0 | match |
| MDE / relative | 0.00223796194542 / 39.0836% | 0.00223796194542 / 39.0836% | 0 | match |
| Power at 26,217 / 26,218 | 0.7999949661 / 0.8000099249 | identical | 0 | match |
| Bonferroni n per group | 43,641 | 43,641 | exact | match |
| Spend n (0.25 / 0.50 / 1.00) | 56,449 / 14,113 / 3,529 | 56,449 / 14,113 / 3,529 | exact | match |
| HTE newbie (CATE, diff, SE, p) | see guide §5.5 | old/new 0.077833/0.075305, diff −0.002528, SE 0.006754, p 0.708201 (visit); 0.006207/0.007396, +0.001189, 0.001843, 0.518708; 0.577967/0.960020, +0.382053, 0.290661, 0.188702 | 0 | match |
| Spend interaction CI | [−0.187631, 0.951737] | [−0.187631, 0.951737] | 0 | match |
| Channel spend CATE | 1.209129 / 0.564074 / 0.850449 | 1.209129 / 0.564074 / 0.850449 | 0 | match |
| 12 interaction tests | 0 raw sig, 0 Holm, min raw p ≈ 0.153701, all Holm = 1 | 0 / 0, min raw 0.1537013, max Holm 1.0 | 0 | match |
| Profit table (cost, profit, SE, CI, BE, ROI) | guide §5.6 | 0.10/0.130948/0.043574/[0.045545, 0.216352]/0.230948/1.30948; 0.10/0.027324/0.039100/[−0.049311, 0.103958]/0.127324/0.273237; 0/0.103624/0.047885/[0.009771, 0.197478]/0.103624/NaN | 0 | match |
| Subgroup profit | 0.073390 / −0.065813 / 0.188006 / 0.119686 | identical | 0 | match |
| Policies (.10 expected / .10 conservative / .20 expected) | Mens,Mens / No,Mens / No,Mens | identical | exact | match |
| Weights / plug-in value | 0.49775 / 0.50225 / 0.13095589778461994 | identical | 0 | match |

**Interpretation.** No discrepancy requires a tolerance discussion: every checked quantity reproduces to the stated
precision, including the bootstrap values, which is expected because the seed and RNG call order were preserved.
The bootstrap mean/bias values carry simulation error at B = 5,000 and are not used as a bias correction.

## 5. A01–A12 acceptance table

| ID | Status | Evidence | Remaining action |
|---|---|---|---|
| A01 | **PASS** | Clean `.venv-verify` (Python 3.14.6) installed with `pip install -e ".[dev]"`; `pip check` → "No broken requirements found."; `hillstrom.__file__` points into this repo; `requirements-lock.txt` generated from that env and **re-validated** in a second clean venv installed from the lock file only (`pip install -r requirements-lock.txt` → `pip check` clean → `pip install -e . --no-deps` → `pytest tests/ -q` = 33 passed in 11.26 s) | None |
| A02 | **PASS** | `data/hillstrom.csv` 64,000 × 12, SHA-256 `0E5893…AECE`; byte-identical to the official 2008 download (downloaded 2026-12-12 and hashed: same SHA-256); `load_experiment_data` passes the contract (columns, missing, group labels, binary outcomes, finite non-negative spend) | None |
| A03 | **PASS** | Notebook 01: quality table (0 missing, 6,562 duplicate rows, 0 invalid treatment/visit/conversion/spend), SRM χ² 0.202531 (p 0.903693, cross-checked with `scipy.stats.chisquare` via `np.isclose` assertions), 54 SMDs, max abs 0.016899, 0 ≥ 0.1; `figures/covariate_balance.png` with the 0.1 line. Report explicitly states this is not proof of randomization | None |
| A04 | **PASS** | `pytest tests/ --collect-only -q` → 33 collected; `pytest tests/ -v` → 33 passed in 2.59 s, exit 0; 0 new tests added, 0 removed | None |
| A05 | **PASS** | Five notebooks executed by `nbconvert --execute` with kernel `hillstrom-delivery-verify`, exit 0, durations 11.1 / 15.1 / 9.4 / 9.2 / 10.6 s; zero error outputs; every non-empty code cell has an execution count; outputs saved in place | None |
| A06 | **PASS** | §4 reconciliation: all 9 ATE/SE/CI rows, correction counts, bootstrap table, power/n/MDE, HTE rows and the 12-test family match the reference values to the stated precision | None |
| A07 | **PASS** | Notebook 05 outputs: profit 0.130948 / 0.027324 / 0.103624, CIs, break-even 0.230948 / 0.127324 / 0.103624, ROI 1.3095 / 0.2732 / NaN, 5×5 sensitivity grid, three policy scenarios, weights 0.49775 / 0.50225, plug-in value 0.13095589778461994 | None |
| A08 | **PASS** | `figures/` contains the six required PNGs plus `profit_sensitivity_heatmap.png`, all 300 dpi, 127 KB–327 KB, visually inspected (units, CI, zero line, assumption labels, colour-blind palette); written by `fig.savefig` in the executed cells | None |
| A09 | **PASS** | `README.md` (English default, links `README.zh-CN.md`) and `README.zh-CN.md` (links back); the same nine effects, CIs, pp/USD units, SRM/SMD, bootstrap, power, HTE, profit and policy numbers in both; reproducible install/execute commands in both; figure links are relative `figures/*.png` paths | None |
| A10 | **PASS** | `docs/project_report.md`: Executive Summary + RQ1–RQ6, evidence-grade table (allowed vs forbidden claims), limitations (internal/external validity, low conversion, no ID, economic assumptions, selection optimism), next-experiment design, reproducibility and references | None |
| A11 | **PASS** | Local: no credentials, tokens, absolute paths, usernames or row-level customer records in the publishable files (scans below); raw CSV excluded by `.gitignore`; provenance and licence position recorded in `data/README.md`; no pre-existing Git history to leak. Publication: approved on 2026-12-12 (public, no licence, screenshots included); repo <https://github.com/yunfe12hao/hillstrom-ab-testing>, branch `main`, commit `6b9473a9…`, 34 files, `csv_present=False`; README figures, Chinese README, notebook preview and report all verified on the remote (§7) | None |
| A12 | **PASS** | No new modules, no new algorithms, no changed analysis definitions; `src/` and `tests/` untouched; statistical parameters identical; conclusions stated with their evidence limits; empty/placeholder files filled rather than replaced with a different project | None |

**Security scans performed (A11 local part)**

- `Select-String` over all notebooks, docs, `src/`, `tests/`, READMEs, `pyproject.toml`, lock file for local
  absolute-path patterns (drive letters, home directories, desktop paths, conda install prefixes, forward-slash
  variants) → **no matches**.
- Scan for credential-like patterns (API keys, tokens, passwords, secrets, private-key blocks) → **no matches**.
- Scan of every saved notebook output for raw customer rows (12-column records) → only `df.info()` (schema),
  `describe(include="all").T` (aggregates) and the 15-row aggregate SMD table remain; `df.head()` and the
  64,000 × 18 dummy matrix are gone.
- Note for release: the notebooks still embed the original lesson screenshots as markdown attachments
  (3 + 5 + 2 + 2 + 2). They contain no customer data or credentials, but they are third-party teaching material.
  **The repository owner approved publishing them together with the notebooks on 2026-12-12.**

## 6. Known limitations and blockers

1. **Code licence not chosen** (the repository owner's decision on 2026-12-12: no MIT/other `LICENSE`). The
   original release page has no explicit data licence, so the CSV stays local and only aggregate results are
   published. No licence is granted for the code or the data by this repository.
2. **Deprecation warnings** (`verify_integrity`) are left in place because changing them is not required for the
   analysis and the guide forbids unnecessary refactors; they will need attention on the next major pandas release.
3. **Notebook size**: 0.31–0.80 MB each, largely due to embedded screenshots and figures. Acceptable for GitHub,
   but worth knowing if a follow-up asks for smaller diffs.
4. **Kernel name in notebook metadata** remains the generic `python3`, so readers pick their own kernel; the
   verified execution used `hillstrom-delivery-verify` (documented in §3.3 and in the READMEs' commands).
5. **Four pre-existing whitespace warnings** (`git diff --check`) remain in `src/hillstrom/heterogeneity.py`,
   `src/hillstrom/inference.py` and `tests/test_heterogeneity.py`. They belong to the original author's code and
   were left untouched on purpose; they are not introduced by this delivery.

## 7. Publication record and approval

**Approval received** on 2026-12-12: repository name `hillstrom-ab-testing`, visibility **public**, **no MIT** (or
other) licence added, lesson screenshots in the notebooks published together with them.

| Item | Actual value |
|---|---|
| Repository | <https://github.com/yunfe12hao/hillstrom-ab-testing> |
| Owner / visibility | `yunfe12hao` / **public** (API `private=false`, `visibility=public`; page readable without sign-in) |
| Branch / default branch | `main` / `main` |
| Published commits | `6b9473a96f50cb8fc87c56a82ac388d36dda5fe2` (delivery) followed by small follow-up commits that record the verification itself |
| Local HEAD vs remote | identical after every push (`git ls-remote origin` compared with `git rev-parse HEAD`; branch tip is the last commit that touched this report) |
| Files published | 34 blobs; `data/hillstrom.csv` absent (API tree check `csv_present=False`) |
| Excluded via `.gitignore` | `data/hillstrom.csv`, `.venv-verify/`, `__pycache__/`, `*.egg-info/`, `.pytest_cache/`, `notebooks/verified_*.ipynb` |
| Execution date | 2026-12-12 |

**Remote verification performed (2026-12-12)**

- Repository page loads over HTTPS and renders `README.md`; all six embedded figures resolve with real intrinsic
  sizes (`covariate_balance.png` 2968×2368, `treatment_effects.png` 4472×1484, `bootstrap_distribution.png`
  4770×1425, `power_curves.png` 2970×1768, `heterogeneous_effects.png` 3872×1238, `profit_sensitivity.png`
  2669×1468) — no broken image links.
- `README.zh-CN.md` renders with its Chinese text intact and its `[English](README.md)` back-link; the English
  page carries `[简体中文](README.zh-CN.md)`.
- `notebooks/02_treatment_effects.ipynb` opens in GitHub's notebook preview: the Preview tab is active, cell
  sources carry `In [n]:` execution prompts and saved outputs render (e.g. the 9-row outcome summary table with
  `N`, `Mean`, `Std`, `Total` and the `(9, 6)` shape print). No error outputs are displayed.
- `docs/project_report.md` renders (Chinese body with the English Executive Summary).
- Repo API: `private=false`, `default_branch=main`, 34 files, no `.csv` in the tree.
- No release, tag, wiki, Pages or extra branch was created; no visibility change was made after creation.

**Status of A11:** PASS (local security review + approved publication + remote verification).
