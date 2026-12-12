import pytest
import numpy as np

from hillstrom.inference import adjust_pvalues

from hillstrom.inference import (
    two_proportion_ztest,
    welch_ttest,
    estimate_effect_intervals
)


def test_ztest_equal_proportions():

    statistic, p_value = two_proportion_ztest(
        p_treatment=0.2,
        p_reference=0.2,
        n_treatment=1000,
        n_reference=1000
    )

    assert statistic == pytest.approx(0)
    assert p_value == pytest.approx(1)


def test_ztest_invalid_proportion():

    with pytest.raises(ValueError):

        two_proportion_ztest(
            p_treatment=1.5,
            p_reference=0.2,
            n_treatment=1000,
            n_reference=1000
        )


def test_welch_equal_means():

    statistic, p_value, df = welch_ttest(
        mean_treatment=10,
        mean_reference=10,
        std_treatment=5,
        std_reference=8,
        n_treatment=100,
        n_reference=150
    )

    assert statistic == pytest.approx(0)
    assert p_value == pytest.approx(1)
    assert df > 0


def test_invalid_confidence_level():

    with pytest.raises(ValueError):

        estimate_effect_intervals(
            outcome_summary=None,
            confidence_level=1.5
        )

# Bonferroni 计算正确性
def test_bonferroni_adjustment():

    p_values = [0.001, 0.01, 0.4]

    adjusted = adjust_pvalues(
        p_values,
        method="bonferroni"
    )

    np.testing.assert_allclose(
        adjusted,
        [0.003, 0.03, 1.0]
    )

# Holm 累积最大值
def test_holm_cumulative_maximum():

    p_values = [
        0.001, 0.007, 0.012, 0.028, 0.040
    ]

    adjusted = adjust_pvalues(
        p_values,
        method="holm"
    )

    np.testing.assert_allclose(
        adjusted,
        [0.005, 0.028, 0.036, 0.056, 0.056]
    )

# 恢复原始顺序
def test_holm_preserves_original_order():

    p_values = [
        0.028, 0.001, 0.040, 0.007, 0.012
    ]

    adjusted = adjust_pvalues(
        p_values,
        method="holm"
    )

    np.testing.assert_allclose(
        adjusted,
        [0.056, 0.005, 0.056, 0.028, 0.036]
    )

# 非法 p-value
# @pytest.mark.parametrize 允许使用同一个测试函数检查多个不同的输入条件，避免重复编写几乎相同的测试代码。
@pytest.mark.parametrize(
    "p_values",
    [
        [],
        [-0.1, 0.2],
        [0.1, 1.5],
        [0.1, np.nan]
    ]
)
def test_invalid_pvalues(p_values):

    with pytest.raises(ValueError):
        adjust_pvalues(
            p_values,
            method="holm"
        )


