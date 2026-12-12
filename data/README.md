# Data

## Source

The dataset is the public **MineThatData E-Mail Analytics And Data Mining Challenge** dataset, released by
Kevin Hillstrom on 20 March 2008.

- Original release announcement: <https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html>
  (reachable on 2026-12-12)
- Official file linked from that post:
  `http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv`
  (reachable on 2026-12-12, HTTP 200)

The blog post describes a historical e-mail test on 64,000 customers who had purchased within the previous
twelve months. Customers were randomly assigned in equal proportions to a men's-merchandise e-mail, a
women's-merchandise e-mail, or no e-mail; outcomes were tracked for two weeks. This repository is a
re-analysis of that public dataset. No new experiment was run and no campaign was deployed by the author.

## Expected local path

```
data/hillstrom.csv
```

Every notebook reads `Path("../data/hillstrom.csv")` relative to the `notebooks/` working directory.

## Verified file identity (2026-12-12)

| Property | Value |
|---|---|
| Rows | 64,000 |
| Columns | 12 |
| File size | 3,964,977 bytes |
| SHA-256 | `0E5893329D8B93CEFECC571777672028290AB69865718020C78C7284F291AECE` |

The local file was hashed and compared against the official 2008 download: the SHA-256 values are identical,
so the analysis runs on the original released file, not on a re-created or edited copy.

## Columns

| Column | Role | Type | Notes |
|---|---|---|---|
| `recency` | pre-treatment covariate | integer | months since last purchase |
| `history_segment` | pre-treatment covariate | categorical (7 levels) | past-year spend bucket, e.g. `2) $100 - $200` |
| `history` | pre-treatment covariate | float | past-year spend in USD |
| `mens` | pre-treatment covariate | 0/1 | purchased men's merchandise in the past year |
| `womens` | pre-treatment covariate | 0/1 | purchased women's merchandise in the past year |
| `zip_code` | pre-treatment covariate | categorical (3 levels) | `Urban`, `Surburban`, `Rural` |
| `newbie` | pre-treatment covariate | 0/1 | new customer within the past twelve months |
| `channel` | pre-treatment covariate | categorical (3 levels) | `Multichannel`, `Phone`, `Web` |
| `segment` | treatment assignment | categorical (3 levels) | `Mens E-Mail`, `Womens E-Mail`, `No E-Mail` |
| `visit` | post-treatment outcome | 0/1 | visited the website within two weeks |
| `conversion` | post-treatment outcome | 0/1 | purchased within two weeks |
| `spend` | post-treatment outcome | float | dollars spent within two weeks |

`mens` / `womens` describe the product category of past purchases, not the customer's gender. `segment` is
the randomization variable and is never used as a covariate or a subgrouping variable.

Data-quality facts that are intentionally **not** "fixed":

- 6,562 rows are exact duplicates across all 12 columns. There is no customer identifier, so these are
  indistinguishable customers, not verified duplicates; all rows are retained.
- Categorical spellings are kept as released (e.g. `Surburban`); no relabeling is applied to the analysis.
- Continuous variables (`recency`, `history`, `spend`) are not trimmed or winsorised; their extreme values
  are part of the released data.

## Licensing and redistribution

The original release page contains **no explicit license or redistribution statement**. Public download
availability is not the same as permission to redistribute. Therefore:

- the raw CSV is **not** committed to this repository (see `.gitignore`);
- only aggregate results, figures and notebooks are published;
- anyone reproducing the analysis should download the file from the official URL above (or another source
  whose provenance they can verify) and place it at `data/hillstrom.csv`.

The code license, if any, is separate from the data and is not implied by this note.
