import numpy as np
import pandas as pd
import pytest

from hillstrom.bootstrap import (
    bootstrap_means,
    bootstrap_pairwise_effects
)

from hillstrom.config import (
    GROUP_ORDER,
    TREATMENT_COLUMN,
    CONTROL_GROUP,
    TREATMENT_GROUPS
)

# 常数样本
def test_bootstrap_constant_sample():

    values = np.full(10, 5.0)

    estimates = bootstrap_means(
        values=values,
        n_resamples=100,
        rng=np.random.default_rng(42)
    )

    np.testing.assert_allclose(
        estimates,
        np.full(100, 5.0)
    )

# 随机结果可复现
def test_bootstrap_reproducibility():

    values = np.arange(20)

    estimates_a = bootstrap_means(
        values=values,
        n_resamples=100,
        rng=np.random.default_rng(42)
    )

    estimates_b = bootstrap_means(
        values=values,
        n_resamples=100,
        rng=np.random.default_rng(42)
    )

    np.testing.assert_array_equal(
        estimates_a,
        estimates_b
    )

# 非法数据
@pytest.mark.parametrize(
    "values",
    [
        [],
        [1.0],
        [1.0, np.nan]
    ]
)
def test_bootstrap_invalid_sample(values):

    with pytest.raises(ValueError):

        bootstrap_means(
            values=values,
            n_resamples=100,
            rng=np.random.default_rng(42)
        )

# 组间效应一致性  验证之前讨论过的三个组间 Bootstrap ATE 之间的数学关系
def test_pairwise_bootstrap_consistency():

    df = pd.DataFrame({
        TREATMENT_COLUMN: np.repeat(
            GROUP_ORDER, 3
        ),
        "spend": [
            0, 1, 2,
            0, 3, 6,
            0, 2, 4
        ]
    })

    summary, distributions = (
        bootstrap_pairwise_effects(
            df=df,
            n_resamples=100,
            random_state=42
        )
    )

    mens, womens = TREATMENT_GROUPS

    mens_control = distributions[
        (mens, CONTROL_GROUP)
    ]

    womens_control = distributions[
        (womens, CONTROL_GROUP)
    ]

    mens_womens = distributions[
        (mens, womens)
    ]

    np.testing.assert_allclose(
        mens_control - womens_control,
        mens_womens,
        atol=1e-12
    )

    np.testing.assert_allclose(
        summary["ATE"],
        [2.0, 1.0, 1.0]
    )

    assert distributions.shape == (100, 3)