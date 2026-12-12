import numpy as np
import pandas as pd

from .config import (
    EXPECTED_COLUMNS,
    TREATMENT_COLUMN,
    GROUP_ORDER,
    OUTCOME_COLUMNS,
    BINARY_OUTCOMES
)


def load_experiment_data(csv_path):
    """Load and validate Hillstrom experiment data."""

    df = pd.read_csv(csv_path)

    # 1. 统一列名
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
    )

    if not df.columns.is_unique:
        raise ValueError("Duplicate column names detected.")

    # 2. 检查必要字段
    missing_columns = (
        set(EXPECTED_COLUMNS)
        - set(df.columns)
    )

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    # 3. 检查缺失值
    if df[EXPECTED_COLUMNS].isna().any().any():
        raise ValueError("Missing experiment values detected.")

    # 4. 检查实验组
    observed_groups = set(df[TREATMENT_COLUMN])

    if observed_groups != set(GROUP_ORDER):
        raise ValueError(
            f"Unexpected experiment groups: {observed_groups}"
        )

    # 5. 检查结果变量类型
    for column in OUTCOME_COLUMNS:
        if not pd.api.types.is_numeric_dtype(df[column]):
            raise ValueError(
                f"Non-numeric outcome: {column}"
            )

    # 6. 检查二进制结果变量
    for column in  BINARY_OUTCOMES:

        if not df[column].isin([0, 1]).all():
            raise ValueError(
                f"Invalid binary outcome: {column}"
            )

    # 7. 检查消费金额
    spend = df["spend"].to_numpy()

    if not np.isfinite(spend).all():
        raise ValueError("Non-finite spend values detected.")

    if (spend < 0).any():
        raise ValueError("Negative spend values detected.")

    return df