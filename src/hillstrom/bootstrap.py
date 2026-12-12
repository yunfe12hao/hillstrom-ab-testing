import numpy as np
import pandas as pd


from .config import (
    GROUP_ORDER,
    COMPARISONS,
    TREATMENT_COLUMN,
    OUTCOME_COLUMNS
)

# 实现 bootstrap_means()
def bootstrap_means(
    values,
    n_resamples,
    rng,
    batch_size=64
):
    """生成样本均值的 Bootstrap 重抽样统计量。"""

    #  输入归一化 不管传进来的是 list、tuple 还是 int 型 ndarray，统一转成 float64 一维数组
    values = np.asarray(
        values,
        dtype=float
    )

    # 必须是一维样本，且至少包含两个观测值
    if values.ndim != 1 or values.size < 2:
        raise ValueError(
            "Expected a 1D sample with at least two observations."
        )

    # 样本中不允许出现 NaN / inf
    if not np.isfinite(values).all():
        raise ValueError(
            "Non-finite sample values."
        )

    # 重抽样次数必须是 >= 2 的整数
    # 类型检查：isinstance(对象, 类型元组) 只要对象是元组里任意一种类型的实例，就返回 True
    if (
        not isinstance(n_resamples, (int, np.integer))
        or n_resamples < 2
    ):
        raise ValueError(
            "At least two bootstrap resamples are required."
        )

    # 批大小必须是正整数
    if (
        not isinstance(batch_size, (int, np.integer))
        or batch_size < 1
    ):
        raise ValueError(
            "Batch size must be a positive integer."
        )

    n = values.size

    means = np.empty(
        n_resamples,
        dtype=float
    )

    # 分批生成重抽样结果，避免一次性占用过多内存
    for start in range(
        0,
        n_resamples,
        batch_size
    ):

        end = min(
            start + batch_size,
            n_resamples
        )

        # 当前批次实际的重抽样次数（最后一批可能不满）
        current_batch_size = end - start

        # 对每个重抽样各抽取 n 个下标，等价于有放回抽样
        indices = rng.integers(
            low=0,
            high=n,
            size=(current_batch_size, n)
        )

        # 按索引取出对应的样本值
        samples = values[indices]

        # 对每个重抽样在行方向上求均值
        means[start:end] = samples.mean(
            axis=1
        )

    return means

# 实现 bootstrap_pairwise_effects()
def bootstrap_pairwise_effects(
    df,
    outcome="spend",
    n_resamples=5000,
    confidence_level=0.95,
    random_state=42
):
    """使用组内自举（bootstrap）估计两两效应。
    返回两个东西：一张给汇报看的汇总表 + 一张给画图/复核用的原始分布（可以自己画直方图、算其他分位数、做 BCa、检查分布是否偏斜）。
    """

    if outcome not in OUTCOME_COLUMNS:
        raise ValueError(
            f"Unsupported outcome: {outcome}"
        )

    if not 0 < confidence_level < 1:
        raise ValueError(
            "Confidence level must be between 0 and 1."
        )

    rng = np.random.default_rng(
        random_state
    )

    observed_means = {}
    resampled_means = {}

    # 1. 为每个实验组生成 Bootstrap Mean
    for group in GROUP_ORDER:

        values = df.loc[
            df[TREATMENT_COLUMN] == group,
            outcome
        ].to_numpy(dtype=float)

        resampled_means[group] = bootstrap_means(
            values=values,
            n_resamples=n_resamples,
            rng=rng
        )

        observed_means[group] = values.mean()

    # 2. 计算置信区间分位数
    alpha = 1 - confidence_level

    quantiles = [
        alpha / 2,
        1 - alpha / 2
    ]

    records = []
    distributions = {}

    # 3. 计算两两处理效应
    for treatment, reference in COMPARISONS:

        observed_ate = (
            observed_means[treatment]
            - observed_means[reference]
        )

        bootstrap_estimates = (
            resampled_means[treatment]
            - resampled_means[reference]
        )

        bootstrap_mean = (
            bootstrap_estimates.mean()
        )

        bootstrap_se = (
            bootstrap_estimates.std(ddof=1)
        )

        bootstrap_bias = (
            bootstrap_mean - observed_ate
        )

        ci_lower, ci_upper = np.quantile(
            bootstrap_estimates,
            quantiles
        )

        records.append({
            "Outcome": outcome,
            "Treatment": treatment,
            "Reference": reference,
            "ATE": observed_ate,
            "BootstrapMean": bootstrap_mean,
            "BootstrapSE": bootstrap_se,
            "BootstrapBias": bootstrap_bias,
            "BootstrapCI_Lower": ci_lower,
            "BootstrapCI_Upper": ci_upper,
            "NResamples": n_resamples,
            "ConfidenceLevel": confidence_level
        })
        # distributions 字典以 (treatment, reference) 为键、存整条差值序列
        distributions[
            (treatment, reference)
        ] = bootstrap_estimates

    # 4. 构建汇总表
    summary_df = pd.DataFrame(records)

    # 5. 保留完整 Bootstrap 分布
    distributions_df = pd.DataFrame(
        distributions
    )

    # 用 MultiIndex 做成双层列名（Treatment / Reference），行索引命名为 Resample
    distributions_df.columns = (
        pd.MultiIndex.from_tuples(
            list(distributions.keys()),
            names=["Treatment", "Reference"]
        )
    )
    distributions_df.index.name = "Resample"

    return summary_df, distributions_df