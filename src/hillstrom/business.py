import numpy as np
import pandas as pd

def estimate_incremental_profit(
    effects_df,
    margin_rate,
    treatment_costs
):
    """Convert spend treatment effects into incremental profits."""

    if not np.isfinite(margin_rate):
        raise ValueError("Invalid margin rate.")

    if not 0 < margin_rate <= 1:
        raise ValueError("Margin rate must be in (0, 1].")

    # 仅处理消费金额这一结果变量
    results = effects_df.loc[
        effects_df["Outcome"] == "spend"
    ].copy()

    if results.empty:
        raise ValueError("No spend effects found.")

    # 为每个实验策略匹配营销成本
    treatment_cost = results["Treatment"].map(  # 根据 results 表里 Treatment 列记录的每种处理方式，去 treatment_costs 字典里查出对应的成本，生成一列该处理的成本数据。
        treatment_costs
    )

    reference_cost = results["Reference"].map(
        treatment_costs
    )

    if treatment_cost.isna().any() or reference_cost.isna().any():
        raise ValueError("Missing treatment cost.")

    cost_values = pd.concat([
        treatment_cost,
        reference_cost
    ]).to_numpy(dtype=float)

    if not np.isfinite(cost_values).all():
        raise ValueError("Non-finite treatment cost.")

    if (cost_values < 0).any():
        raise ValueError("Treatment costs cannot be negative.")

    # 实验组与参照组之间的增量营销成本
    results["IncrementalCost"] = (
        treatment_cost.astype(float)
        - reference_cost.astype(float)
    )

    results["MarginRate"] = margin_rate

    results["IncrementalRevenue"] = results["ATE"]

    results["IncrementalContribution"] = (
        margin_rate * results["ATE"]
    )

    # 人均增量净利润
    results["IncrementalProfit"] = (
        results["IncrementalContribution"]
        - results["IncrementalCost"]
    )

    # 利润标准误
    results["ProfitSE"] = (
        margin_rate * results["SE"]
    )

    # 利润置信区间
    results["ProfitCI_Lower"] = (
        margin_rate * results["CI_Lower"]
        - results["IncrementalCost"]
    )

    results["ProfitCI_Upper"] = (
        margin_rate * results["CI_Upper"]
        - results["IncrementalCost"]
    )

    # 盈亏平衡增量营销成本
    results["BreakEvenCost"] = (
        results["IncrementalContribution"]
    )

    # 仅在增量营销成本为正时计算 ROI
    results["ROI"] = np.nan

    positive_cost = results["IncrementalCost"] > 0

    results.loc[positive_cost, "ROI"] = (
        results.loc[positive_cost, "IncrementalProfit"]
        / results.loc[positive_cost, "IncrementalCost"]
    )

    return results

# 实现营销策略选择
def select_subgroup_policy(
    profit_df,
    subgroup_col="Subgroup",
    reference_group="No E-Mail",
    conservative=False
):
    """Select a candidate treatment policy for each subgroup."""

    candidates = profit_df.loc[
        (profit_df["Outcome"] == "spend")
        &
        (profit_df["Reference"] == reference_group)
    ].copy()

    if candidates.empty:
        raise ValueError("No eligible treatment comparisons.")

    # 期望利润规则 / 保守规则
    score_col = (
        "ProfitCI_Lower"
        if conservative
        else "IncrementalProfit"
    )

    if candidates.duplicated([
        subgroup_col,
        "Treatment"
    ]).any():
        raise ValueError("Duplicated treatment candidates.")

    if not np.isfinite(
        candidates[score_col].to_numpy(dtype=float)
    ).all():
        raise ValueError("Invalid policy scores.")

    records = []

    for subgroup, group_df in candidates.groupby(
        subgroup_col,
        observed=True
    ):

        best = group_df.sort_values(
            [score_col, "Treatment"],
            ascending=[False, True]
        ).iloc[0]

        if best[score_col] > 0:

            selected_treatment = best["Treatment"]

            expected_profit = best["IncrementalProfit"]

            decision_score = best[score_col]

        else:

            selected_treatment = reference_group

            expected_profit = 0.0

            decision_score = 0.0

        records.append({
            subgroup_col: subgroup,
            "SelectedTreatment": selected_treatment,
            "ExpectedProfit": expected_profit,
            "DecisionScore": decision_score,
            "DecisionRule": (
                "Conservative"
                if conservative
                else "ExpectedProfit"
            )
        })

    return pd.DataFrame(records)