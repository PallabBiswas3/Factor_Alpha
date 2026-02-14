import numpy as np
import pandas as pd


def zscore(df: pd.DataFrame) -> pd.DataFrame:
    """
    Cross-sectional z-score per date.
    """

    mean = df.mean(axis=1)
    std = df.std(axis=1)

    std = std.replace(0, np.nan)

    z = df.sub(mean, axis=0).div(std, axis=0)

    return z


def make_combined_score(factor_dfs: dict, weights=None) -> pd.DataFrame:
    """
    Combine multiple factor signals using cross-sectional z-scores.
    Handles missing factors safely (institutional style).
    """

    names = list(factor_dfs.keys())

    if weights is None:
        weights = {n: 1.0 for n in names}

    stacked = []

    for name in names:

        df = factor_dfs[name]

        print(f"\nRANKER DEBUG — {name}")
        print("Non-null values:", df.notna().sum().sum())

        z = zscore(df)

        weighted = weights[name] * z

        # stack as multi-index for safe aggregation
        weighted["__factor__"] = name
        stacked.append(weighted.set_index("__factor__", append=True))

    combined = pd.concat(stacked)

    # average across factors ignoring NaNs
    combined = combined.groupby(level=0).mean()

    print("\nCOMBINED SCORE DEBUG")
    print("Total non-null:", combined.notna().sum().sum())
    print("First valid date:", combined.dropna(how="all").index.min())

    return combined
