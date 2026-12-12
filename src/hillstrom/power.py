# 函数	                    已知条件	                      求解目标
# proportion_power()	样本量、MDE         	          Power
# required_proportion_sample_size()	MDE、Power	            Sample Size
# minimum_detectable_proportion_effect()	样本量、Power    MDE

import numpy as np

from scipy.optimize import brentq

from statsmodels.stats.proportion import (
    power_proportions_2indep
)

from scipy.stats import norm

# 实现比例功效计算
def proportion_power(
    baseline,
    effect,
    n_per_group,
    alpha=0.05
):
    """Estimate power for a balanced two-proportion Z-test."""

    if not 0 < baseline < 1:
        raise ValueError("Invalid baseline proportion.")

    if not 0 <= effect < 1 - baseline:
        raise ValueError("Invalid positive effect.")

    if not np.isfinite(n_per_group) or n_per_group < 2:
        raise ValueError("Invalid sample size.")

    if not 0 < alpha < 1:
        raise ValueError("Invalid alpha.")

    return float(
        power_proportions_2indep(
            diff=effect,
            prop2=baseline,
            nobs1=n_per_group,
            ratio=1,
            alpha=alpha,
            alternative="two-sided",
            return_results=False
        )
    )

# 根据目标 Power 求解 Sample Size
def required_proportion_sample_size(
    baseline,
    effect,
    target_power=0.80,
    alpha=0.05
):
    """Find the required sample size per group."""

    if not alpha < target_power < 1:
        raise ValueError("Invalid target power.")

    if effect <= 0:
        raise ValueError("Effect must be positive.")

    def objective(n):
        return (
            proportion_power(
                baseline=baseline,
                effect=effect,
                n_per_group=n,
                alpha=alpha
            )
            - target_power
        )

    lower = 2
    upper = 1_000_000_000

    if objective(lower) >= 0:
        return lower

    if objective(upper) < 0:
        raise ValueError(
            "Required sample size exceeds search limit."
        )

    required_n = brentq(
        objective,
        lower,
        upper
    )

    return int(np.ceil(required_n))

# 根据样本量反向求解 MDE
def minimum_detectable_proportion_effect(
    baseline,
    n_per_group,
    target_power=0.80,
    alpha=0.05
):
    """Find the positive effect detectable at target power."""

    if not alpha < target_power < 1:
        raise ValueError("Invalid target power.")

    if not 0 < baseline < 1:
        raise ValueError("Invalid baseline.")

    def objective(effect):
        return (
            proportion_power(
                baseline=baseline,
                effect=effect,
                n_per_group=n_per_group,
                alpha=alpha
            )
            - target_power
        )

    lower = 0.0

    upper = (
        (1 - baseline)
        * (1 - 1e-10)
    )

    if objective(upper) < 0:
        raise ValueError(
            "Target power cannot be reached."
        )

    return float(
        brentq(
            objective,
            lower,
            upper
        )
    )

def required_mean_sample_size(
    effect,
    std_treatment,
    std_reference,
    target_power=0.80,
    alpha=0.05
):
    """Approximate sample size for a two-sample mean comparison."""

    values = np.array([
        effect,
        std_treatment,
        std_reference
    ], dtype=float)

    if not np.isfinite(values).all():
        raise ValueError("Non-finite input.")

    if effect <= 0:
        raise ValueError("Effect must be positive.")

    if std_treatment < 0 or std_reference < 0:
        raise ValueError("Invalid standard deviation.")

    variance_sum = (
        std_treatment ** 2
        + std_reference ** 2
    )

    if variance_sum <= 0:
        raise ValueError("Invalid total variance.")

    if not 0 < alpha < target_power < 1:
        raise ValueError("Invalid alpha or power.")

    z_alpha = norm.ppf(
        1 - alpha / 2
    )

    z_beta = norm.ppf(
        target_power
    )

    n = (
        (z_alpha + z_beta) ** 2
        * variance_sum
        / effect ** 2
    )

    return max(2, int(np.ceil(n)))