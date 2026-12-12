import pytest
import pandas as pd
import numpy as np

from hillstrom.business import (
    estimate_incremental_profit,
    select_subgroup_policy
)


@pytest.fixture
def synthetic_effects():

    return pd.DataFrame({
        "Subgroup": [0, 1],

        "Outcome": [
            "spend",
            "spend"
        ],

        "Treatment": [
            "Mens E-Mail",
            "Mens E-Mail"
        ],

        "Reference": [
            "No E-Mail",
            "No E-Mail"
        ],

        "ATE": [0.5, 1.0],

        "SE": [0.2, 0.2],

        "CI_Lower": [0.1, 0.6],

        "CI_Upper": [0.9, 1.4]
    })

# 验证增量利润计算
def test_incremental_profit(synthetic_effects):

    results = estimate_incremental_profit(
        effects_df=synthetic_effects,
        margin_rate=0.30,
        treatment_costs={
            "No E-Mail": 0,
            "Mens E-Mail": 0.10
        }
    )

    profits = results["IncrementalProfit"].to_numpy()

    assert profits == pytest.approx([
        0.05,
        0.20
    ])

# 2：验证标准误与置信区间转换
def test_profit_uncertainty(synthetic_effects):

    results = estimate_incremental_profit(
        effects_df=synthetic_effects,
        margin_rate=0.30,
        treatment_costs={
            "No E-Mail": 0,
            "Mens E-Mail": 0.10
        }
    )

    assert results["ProfitSE"].to_numpy() == pytest.approx([
        0.06,
        0.06
    ])

    assert results["ProfitCI_Lower"].to_numpy() == pytest.approx([
        -0.07,
        0.08
    ])

    assert results["ProfitCI_Upper"].to_numpy() == pytest.approx([
        0.17,
        0.32
    ])

# Test 3：验证 ROI
def test_roi(synthetic_effects):

    results = estimate_incremental_profit(
        effects_df=synthetic_effects,
        margin_rate=0.30,
        treatment_costs={
            "No E-Mail": 0,
            "Mens E-Mail": 0.10
        }
    )

    assert results["ROI"].to_numpy() == pytest.approx([
        0.5,
        2.0
    ])

# Test 4：验证零增量成本时的 ROI
def test_zero_incremental_cost(synthetic_effects):

    results = estimate_incremental_profit(
        effects_df=synthetic_effects,
        margin_rate=0.30,
        treatment_costs={
            "No E-Mail": 0,
            "Mens E-Mail": 0
        }
    )

    assert results["ROI"].isna().all()

# Test 5：验证客户选择策略
def test_policy_selection(synthetic_effects):

    profits = estimate_incremental_profit(
        effects_df=synthetic_effects,
        margin_rate=0.30,
        treatment_costs={
            "No E-Mail": 0,
            "Mens E-Mail": 0.20
        }
    )

    policy = select_subgroup_policy(
        profits
    ).set_index("Subgroup")

    assert policy.loc[0, "SelectedTreatment"] == "No E-Mail"

    assert policy.loc[1, "SelectedTreatment"] == "Mens E-Mail"

    assert policy.loc[1, "ExpectedProfit"] == pytest.approx(
        0.10
    )

# Test 6：验证保守决策规则
def test_conservative_policy(synthetic_effects):

    profits = estimate_incremental_profit(
        effects_df=synthetic_effects,
        margin_rate=0.30,
        treatment_costs={
            "No E-Mail": 0,
            "Mens E-Mail": 0.10
        }
    )

    policy = select_subgroup_policy(
        profits,
        conservative=True
    ).set_index("Subgroup")

    assert policy.loc[0, "SelectedTreatment"] == "No E-Mail"

    assert policy.loc[1, "SelectedTreatment"] == "Mens E-Mail"

# Test 7：验证多个处理之间的选择
def test_multiple_treatment_selection(synthetic_effects):

    womens_effect = synthetic_effects.iloc[[1]].copy()

    womens_effect["Treatment"] = "Womens E-Mail"

    womens_effect["ATE"] = 2.0

    womens_effect["CI_Lower"] = 1.6

    womens_effect["CI_Upper"] = 2.4

    combined = pd.concat(
        [synthetic_effects, womens_effect],
        ignore_index=True
    )

    profits = estimate_incremental_profit(
        effects_df=combined,
        margin_rate=0.30,
        treatment_costs={
            "No E-Mail": 0,
            "Mens E-Mail": 0.10,
            "Womens E-Mail": 0.10
        }
    )

    policy = select_subgroup_policy(
        profits
    ).set_index("Subgroup")

    assert policy.loc[1, "SelectedTreatment"] == "Womens E-Mail"