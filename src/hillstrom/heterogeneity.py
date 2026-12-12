import numpy as np
import pandas as pd

from scipy.stats import norm

from .config import (
    COVARIATE_COLUMNS,
    TREATMENT_COLUMN,
    GROUP_ORDER
)

from .effects import summarize_outcomes

from .inference import estimate_effect_intervals

# 按处理前特征分层，在每一层内估计处理效应并附上置信区间，最后合并成一张对比表。
def estimate_subgroup_effects(
    df,
    subgroup_col,
    confidence_level=0.95
):
    """Estimate treatment effects within pre-treatment subgroups.在处理前的子群体内估计处理效应"""

    if subgroup_col not in COVARIATE_COLUMNS:
        raise ValueError(
            "Subgroup must be a pre-treatment covariate."
        )

    if df[subgroup_col].isna().any():
        raise ValueError(
            "Missing subgroup values."
        )

    results = []

    # 按照处理前特征对客户进行划分
    for subgroup, subgroup_df in df.groupby(
        subgroup_col,
        observed=True
    ):

        group_counts = (
            subgroup_df[TREATMENT_COLUMN]
            .value_counts()
            .reindex(GROUP_ORDER, fill_value=0)
        )

        if (group_counts < 2).any():
            raise ValueError(
                f"Insufficient samples in subgroup {subgroup}."
            )

        # 在每个客户群体内部，分别统计三种实验处理的结果。
        outcome_summary = summarize_outcomes(
            subgroup_df
        )

        # 计算子群体内部的处理效应及其标准误、置信区间
        intervals_df = estimate_effect_intervals(
            outcome_summary,
            confidence_level=confidence_level
        )

        intervals_df.insert(
            0, "Subgroup", subgroup
        )

        intervals_df.insert(
            0, "SubgroupVariable", subgroup_col
        )

        results.append(intervals_df)

    if not results:
        raise ValueError("No subgroups found.")

    return pd.concat(
        results,
        ignore_index=True
    )

# 实现子群体差异检验 
# 取两个子群体的处理效应，算差、算合并标准误、做 z 检验、给置信区间，判断两组的处理效应是否显著不同
def test_subgroup_interaction(
    subgroup_effects,
    group_a,
    group_b,
    confidence_level=0.95
):
    """Compare effects between two disjoint subgroups."""

    if not 0 < confidence_level < 1:
        raise ValueError("Invalid confidence level.")

    if group_a == group_b:
        raise ValueError("Subgroups must be different.")

    fixed_columns = [
        "SubgroupVariable",
        "Outcome",
        "Treatment",
        "Reference"
    ]

    for col in fixed_columns:

        if subgroup_effects[col].nunique() != 1:
            raise ValueError(
                f"Expected a single value for {col}."
            )

    effects = subgroup_effects.set_index(
        "Subgroup",
        verify_integrity=True
    )

    a = effects.loc[group_a]
    b = effects.loc[group_b]

    difference = a["ATE"] - b["ATE"]

    se_a = float(a["SE"])
    se_b = float(b["SE"])

    se = np.sqrt(
        se_a ** 2 + se_b ** 2
    )

    if not np.isfinite(se) or se <= 0:
        raise ValueError(
            "Invalid interaction standard error."
        )

    z_stat = difference / se

    p_value = 2 * norm.sf(
        abs(z_stat)
    )

    alpha = 1 - confidence_level

    critical_value = norm.ppf(
        1 - alpha / 2
    )

    return {
        "SubgroupVariable": a["SubgroupVariable"],
        "Outcome": a["Outcome"],
        "Treatment": a["Treatment"],
        "Reference": a["Reference"],
        "GroupA": group_a,
        "GroupB": group_b,
        "CATE_A": a["ATE"],
        "CATE_B": b["ATE"],
        "EffectDifference": difference,
        "SE": se,
        "CI_Lower": difference - critical_value * se,
        "CI_Upper": difference + critical_value * se,
        "ZStatistic": z_stat,
        "PValue": p_value
    }