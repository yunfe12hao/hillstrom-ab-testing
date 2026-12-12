import numpy as np
import pandas as pd

from .config import (
    TREATMENT_COLUMN,
    OUTCOME_COLUMNS,
    GROUP_ORDER,
    COMPARISONS
)


def summarize_outcomes(df):
    """按实验组汇总结果指标。"""

    records = []

    for group in GROUP_ORDER:

        group_df = df.loc[
            df[TREATMENT_COLUMN] == group
        ]

        for outcome in OUTCOME_COLUMNS:

            values = group_df[outcome]

            records.append({
                "Group": group,
                "Outcome": outcome,
                "N": len(values),
                "Mean": values.mean(),
                "Std": values.std(ddof=1),
                "Total": values.sum()
            })

    return pd.DataFrame(records)

def estimate_pairwise_effects(outcome_summary):
    """基于各组汇总统计量估计两两处理效应。"""

    summary = outcome_summary.set_index(
        ["Group", "Outcome"],   # 使用两个字段共同作为 DataFrame 的索引
        verify_integrity=True   # 保证每一个 Group 与 Outcome 的组合都是唯一的
    )

    records = []

    for treatment, reference in COMPARISONS:

        for outcome in OUTCOME_COLUMNS:

            treatment_stats = summary.loc[
                (treatment, outcome)
            ]

            reference_stats = summary.loc[
                (reference, outcome)
            ]

            treatment_mean = treatment_stats["Mean"]

            reference_mean = reference_stats["Mean"]

            # 绝对处理效应
            absolute_lift = (
                treatment_mean - reference_mean
            )

            # 相对处理效应
            if reference_mean == 0:
                relative_lift = np.nan
            else:
                relative_lift = (
                    absolute_lift / reference_mean
                )

            records.append({
                "Outcome": outcome,
                "Treatment": treatment,
                "Reference": reference,
                "TreatmentN": int(treatment_stats["N"]),
                "ReferenceN": int(reference_stats["N"]),
                "TreatmentMean": treatment_mean,
                "ReferenceMean": reference_mean,
                "ATE": absolute_lift,
                "RelativeLift": relative_lift
            })

    return pd.DataFrame(records)