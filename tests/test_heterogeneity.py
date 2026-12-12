import pytest
import pandas as pd

from hillstrom.heterogeneity import (
    estimate_subgroup_effects,
    test_subgroup_interaction as compare_subgroups
)

# 验证子群体效应计算
@pytest.fixture
def synthetic_df():

    patterns = {
        (0, "No E-Mail"): [0, 0, 1, 1],
        (0, "Mens E-Mail"): [0, 0, 1, 1],
        (0, "Womens E-Mail"): [0, 0, 1, 1],

        (1, "No E-Mail"): [0, 0, 0, 1],
        (1, "Mens E-Mail"): [0, 1, 1, 1],
        (1, "Womens E-Mail"): [0, 0, 1, 1]
    }

    records = []

    for (newbie, segment), values in patterns.items():

        for y in values:

            records.append({
                "newbie": newbie,
                "segment": segment,
                "visit": y,
                "conversion": y,
                "spend": float(y * 10)
            })

    return pd.DataFrame(records)

# 
def test_interaction_difference(synthetic_df):

    results = estimate_subgroup_effects(
        synthetic_df,
        subgroup_col="newbie"
    )

    selected = results.loc[
        (results["Outcome"] == "conversion")
        &
        (results["Treatment"] == "Mens E-Mail")
        &
        (results["Reference"] == "No E-Mail")
    ]

    interaction = compare_subgroups(
        selected,
        group_a=1,
        group_b=0
    )

    assert interaction["EffectDifference"] == pytest.approx(
        0.5
    )

    assert interaction["SE"] == pytest.approx(
        (7 / 24) ** 0.5
    )

    assert 0 <= interaction["PValue"] <= 1


# 禁止处理后变量参与分组
def test_reject_post_treatment_subgroup(
    synthetic_df
):

    with pytest.raises(ValueError):

        estimate_subgroup_effects(
            synthetic_df,
            subgroup_col="visit"
        )

# 禁止相同子群体相互比较
def test_reject_identical_subgroups(
    synthetic_df
):

    results = estimate_subgroup_effects(
        synthetic_df,
        subgroup_col="newbie"
    )

    with pytest.raises(ValueError):

        compare_subgroups(
            results,
            group_a=0,
            group_b=0
        )


def test_subgroup_effects(synthetic_df):

    results = estimate_subgroup_effects(
        synthetic_df,
        subgroup_col="newbie"
    )

    assert len(results) == 18

    selected = results.loc[
        (results["Outcome"] == "conversion")
        &
        (results["Treatment"] == "Mens E-Mail")
        &
        (results["Reference"] == "No E-Mail")
    ].set_index("Subgroup")

    assert selected.loc[0, "ATE"] == pytest.approx(0)

    assert selected.loc[1, "ATE"] == pytest.approx(0.5)