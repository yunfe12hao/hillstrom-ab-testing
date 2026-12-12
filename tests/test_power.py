import pytest

from hillstrom.power import (
    proportion_power,
    required_proportion_sample_size,
    minimum_detectable_proportion_effect,
    required_mean_sample_size
)

def test_power_under_null():

    power = proportion_power(
        baseline=0.05,
        effect=0,
        n_per_group=10000,
        alpha=0.05
    )

    assert power == pytest.approx(0.05)

def test_power_increases_with_sample_size():

    power_small = proportion_power(
        baseline=0.05,
        effect=0.01,
        n_per_group=1000
    )

    power_large = proportion_power(
        baseline=0.05,
        effect=0.01,
        n_per_group=10000
    )

    assert power_large > power_small

def test_required_sample_size():

    baseline = 0.05
    effect = 0.01

    n = required_proportion_sample_size(
        baseline=baseline,
        effect=effect,
        target_power=0.80
    )

    power = proportion_power(
        baseline=baseline,
        effect=effect,
        n_per_group=n
    )

    previous_power = proportion_power(
        baseline=baseline,
        effect=effect,
        n_per_group=n - 1
    )

    assert power >= 0.80
    assert previous_power < 0.80

def test_mde_power_consistency():

    mde = minimum_detectable_proportion_effect(
        baseline=0.05,
        n_per_group=10000,
        target_power=0.80
    )

    power = proportion_power(
        baseline=0.05,
        effect=mde,
        n_per_group=10000
    )

    assert power == pytest.approx(
        0.80,
        abs=1e-8
    )

def test_mean_sample_size_scaling():

    n_large_effect = required_mean_sample_size(
        effect=1.0,
        std_treatment=10,
        std_reference=10
    )

    n_small_effect = required_mean_sample_size(
        effect=0.5,
        std_treatment=10,
        std_reference=10
    )

    assert (
        n_small_effect / n_large_effect
    ) == pytest.approx(
        4,
        rel=0.01
    )