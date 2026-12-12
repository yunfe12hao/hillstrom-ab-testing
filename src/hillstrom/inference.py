import numpy as np
from scipy.stats import norm, t

from .config import BINARY_OUTCOMES, CONTINUOUS_OUTCOMES

from .effects import estimate_pairwise_effects

# 标准误和置信区间
def estimate_effect_intervals(outcome_summary, confidence_level=0.95):
    """估计逐点的正态近似置信区间。"""

    if not 0 < confidence_level < 1:
        raise ValueError("置信水平必须在0到1之间。")

     # 1. 复用已有的处理效应估计函数
    results = estimate_pairwise_effects(outcome_summary)

    # 2. 提取各组样本标准差
    group_stds = outcome_summary[
        ["Group", "Outcome", "Std"]
    ]

    # 3. 关联实验组标准差
    results = results.merge(
        group_stds.rename(columns={
            "Group": "Treatment",
            "Std": "TreatmentStd"
        }),
        on=["Treatment", "Outcome"],
        how="left",
        validate="many_to_one"
    )
    # 4. 关联参照组标准差
    results = results.merge(
        group_stds.rename(columns={
            "Group": "Reference",
            "Std": "ReferenceStd"
        }),
        on=["Reference", "Outcome"],
        how="left",
        validate="many_to_one"
    )

    # 5. 检查统计推断的基本输入条件
    if (results[["TreatmentN", "ReferenceN"]] < 2).any().any():
        raise ValueError(
            "Each group must contain at least two observations."
        )

    stds = results[
        ["TreatmentStd", "ReferenceStd"]
    ].to_numpy()

    if not np.isfinite(stds).all() or (stds < 0).any():
        raise ValueError(
            "Invalid group standard deviations."
        )
    
    # 6. 计算处理效应的标准误
    results["SE"] = np.sqrt(
        results["TreatmentStd"] ** 2
        / results["TreatmentN"]
        +
        results["ReferenceStd"] ** 2
        / results["ReferenceN"]
    )

    if (results["SE"] == 0).any():
        raise ValueError(
            "正态近似退化：标准误为 0（该组样本量或方差不足），已跳过该区间估计。"
        )

    # 7. 计算正态分布临界值
    alpha = 1 - confidence_level
    critical_value = norm.ppf(
        1 - alpha / 2
    )

    # 8. 计算置信区间
    results["CI_Lower"] = (
        results["ATE"] - critical_value * results["SE"]
    )

    results["CI_Upper"] = (
        results["ATE"] + critical_value * results["SE"]
    )

    results["ConfidenceLevel"] = confidence_level

    return results


# 实现 Two-proportion Z-test
def two_proportion_ztest(p_treatment, p_reference, n_treatment, n_reference):
    """检验两个独立样本比例是否相等"""

    if (
        n_treatment < 2
        or n_reference < 2
    ):
        raise ValueError("Insufficient sample size.")

    if not (
        0 <= p_treatment <= 1
        and 0 <= p_reference <= 1
    ):
        raise ValueError("Invalid proportions.")

    # 1. 合并比例
    pooled_p = (p_treatment * n_treatment + p_reference * n_reference) / (n_treatment + n_reference)

    # 2. 原假设下的标准误
    null_se = np.sqrt(
        pooled_p * (1 - pooled_p) * (1 / n_treatment + 1/ n_reference)
    )

    if not np.isfinite(null_se) or null_se <= 0:
        raise ValueError("Invalid null standard error.")

    # 3. Z统计量
    z_stat = (p_treatment - p_reference) / null_se

    # 4. 双侧p-value 不用 1 - norm.cdf(abs(z_stat))而是用norm.sf(abs(z_stat))，是因为当尾部概率非常小时，sf() 通常具有更好的数值稳定性。
    p_value = 2 * norm.sf(abs(z_stat))  # norm.sf(x) 回答「比 x 更极端的值出现的概率有多大」 sf = survival function（生存函数），就是 cdf 的补集——右尾概率.而 cdf 算的是左边累积。

    return z_stat, p_value


# 实现 Welch's t-test
def welch_ttest(
    mean_treatment,
    mean_reference,
    std_treatment,
    std_reference,
    n_treatment,
    n_reference
):
    """检验两总体均值是否相等(两组总体方差未知且总体均值不要求相等的情形下)————Welch's t-test（韦尔奇 t 检验）"""
    if n_treatment < 2 or n_reference < 2:
        raise ValueError("Insufficient sample size.")

    values = np.array([
        mean_treatment,
        mean_reference,
        std_treatment,
        std_reference
    ], dtype=float)

    if not np.isfinite(values).all():
        raise ValueError("Non-finite summary statistics.")

    if std_treatment < 0 or std_reference < 0:
        raise ValueError("Invalid standard deviations.")

    # 1. 两组方差贡献
    v_treatment = (
        std_treatment ** 2
        / n_treatment
    )

    v_reference = (
        std_reference ** 2
        / n_reference
    )

    # 2. 标准误
    se = np.sqrt(
        v_treatment + v_reference
    )

    if not np.isfinite(se) or se <= 0:
        raise ValueError("Invalid standard error.")

    # 3. t统计量
    t_stat = (
        mean_treatment
        - mean_reference
    ) / se

    # 4. Welch自由度
    degrees_of_freedom = (
        (v_treatment + v_reference) ** 2
        /
        (
            v_treatment ** 2 / (n_treatment - 1)
            + v_reference ** 2 / (n_reference - 1)
        )
    )

    # 5. 双侧p-value
    p_value = 2 * t.sf(
        abs(t_stat),
        df=degrees_of_freedom
    )

    return t_stat, p_value, degrees_of_freedom

# 实现统一的假设检验接口
def add_hypothesis_tests(intervals_df, alpha=0.05):
    """给每个「组对 × 指标」的效应估计补上显著性检验：
    类别指标走两比例 Z 检验，数值指标走 Welch t 检验，最后把方法名、检验统计量、p 值、自由度、是否拒绝 H0 拼回表里
    """

    if not 0 < alpha < 1:
        raise ValueError("Alpha must be between 0 and 1.")

    results = intervals_df.copy()

    test_methods = []
    test_statistics = []
    p_values = []
    degrees_of_freedom = []

    for row in results.itertuples(index=False):

        if row.Outcome in BINARY_OUTCOMES:

            statistic, p_value = two_proportion_ztest(
                p_treatment=row.TreatmentMean,
                p_reference=row.ReferenceMean,
                n_treatment=row.TreatmentN,
                n_reference=row.ReferenceN
            )

            method = "Two-proportion Z-test"
            df = np.nan

        elif row.Outcome in CONTINUOUS_OUTCOMES:

            statistic, p_value, df = welch_ttest(
                mean_treatment=row.TreatmentMean,
                mean_reference=row.ReferenceMean,
                std_treatment=row.TreatmentStd,
                std_reference=row.ReferenceStd,
                n_treatment=row.TreatmentN,
                n_reference=row.ReferenceN
            )

            method = "Welch's t-test"

        else:
            raise ValueError(
                f"Unsupported outcome: {row.Outcome}"
            )

        test_methods.append(method)
        test_statistics.append(statistic)
        p_values.append(p_value)
        degrees_of_freedom.append(df)

    results["TestMethod"] = test_methods

    results["TestStatistic"] = test_statistics

    results["DegreesOfFreedom"] = degrees_of_freedom

    results["PValue"] = p_values

    results["Alpha"] = alpha

    results["RejectH0"] = (
        results["PValue"] < alpha
    )

    return results

def adjust_pvalues(p_values, method="holm"):
    """Adjust p-values using Bonferroni or Holm correction."""

    p_values = np.asarray(
        p_values,
        dtype=float
    )

    # 1. 输入校验
    if p_values.ndim != 1 or p_values.size == 0:
        raise ValueError(
            "p_values must be a non-empty 1D array."
        )

    if not np.isfinite(p_values).all():
        raise ValueError("Non-finite p-values.")

    if ((p_values < 0) | (p_values > 1)).any():
        raise ValueError(
            "p-values must be between 0 and 1."
        )

    m = p_values.size

    # 2. Bonferroni correction
    if method == "bonferroni":
        return np.minimum(
            m * p_values,
            1.0
        )

    # 3. Holm correction
    if method == "holm":

        order = np.argsort(p_values)

        sorted_p = p_values[order]

        factors = np.arange(
            m, 0, -1
        )

        raw_adjusted = (
            sorted_p * factors
        )

        adjusted_sorted = np.minimum(
            np.maximum.accumulate(raw_adjusted),
            1.0
        )

        # 恢复原始顺序
        adjusted = np.empty_like(p_values)

        adjusted[order] = adjusted_sorted

        return adjusted

    raise ValueError(
        f"Unsupported correction method: {method}"
    )


def add_multiple_testing_correction(
    inference_df,
    alpha=0.05
):
    """Apply corrections to one family of hypothesis tests."""

    if not 0 < alpha < 1:
        raise ValueError(
            "Alpha must be between 0 and 1."
        )

    results = inference_df.copy()

    p_values = results["PValue"].to_numpy()

    # Bonferroni
    results["PValueBonferroni"] = adjust_pvalues(
        p_values,
        method="bonferroni"
    )

    # Holm
    results["PValueHolm"] = adjust_pvalues(
        p_values,
        method="holm"
    )

    # 记录检验族配置
    results["FamilySize"] = len(results)
    results["FamilyAlpha"] = alpha

    # 校正后的统计决策
    results["RejectH0Bonferroni"] = (
        results["PValueBonferroni"] < alpha
    )

    results["RejectH0Holm"] = (
        results["PValueHolm"] < alpha
    )

    return results