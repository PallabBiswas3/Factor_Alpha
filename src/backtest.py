import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.covariance import LedoitWolf
from . import config, factors, metrics, optimizer, ranker


def run_backtest():

    print("\n==============================")
    print("STARTING BACKTEST PIPELINE")
    print("==============================")

    # -----------------------------
    # Load data
    # -----------------------------
    df = pd.read_csv(f"{config.DATA_DIR}/processed/sp500.csv", parse_dates=["date"])
    df = df[(df.date >= config.START) & (df.date <= config.END)]

    prices = df.pivot(index="date", columns="ticker", values="adj_close")
    volume = df.pivot(index="date", columns="ticker", values="volume")

    returns = prices.pct_change()

    print("\nDATA DIAGNOSTICS")
    print("Prices shape:", prices.shape)
    print("Returns shape:", returns.shape)

    # -----------------------------
    # Compute factors
    # -----------------------------
    print("\nCOMPUTING FACTORS")

    momentum_factor = factors.momentum(prices)
    illiquidity_factor = factors.illiquidity(volume, prices)

    factor_dfs = {
        "momentum": momentum_factor,
        "illiquidity": illiquidity_factor,
    }

    combined_score = ranker.make_combined_score(factor_dfs)

    print("Combined score shape:", combined_score.shape)
    print("Combined score coverage:",
          combined_score.index.min(), "→", combined_score.index.max())

    # -----------------------------
    # Backtest loop
    # -----------------------------
    rebalance_dates = prices.resample("ME").last().index
    print("\nTotal rebalance dates:", len(rebalance_dates))

    portfolio_weights = pd.DataFrame(
        0.0, index=prices.index, columns=prices.columns
    )

    prev_weights = pd.Series(0.0, index=prices.columns)

    # Debug counters
    skips = {
        "missing_score": 0,
        "not_enough_history": 0,
        "small_universe": 0,
        "cov_nan": 0,
        "optimizer_fail": 0,
    }

    trades_executed = 0

    for date in rebalance_dates:

        print(f"\n===== REBALANCE {date.date()} =====")

        if date not in combined_score.index:
            skips["missing_score"] += 1
            print("Skip: no combined score")
            continue

        if returns.loc[:date].shape[0] < 252:
            skips["not_enough_history"] += 1
            print("Skip: insufficient history")
            continue

        cross_section_score = combined_score.loc[date].dropna()

        print("Universe size:", len(cross_section_score))

        if len(cross_section_score) < 100:
            skips["small_universe"] += 1
            print("Skip: universe too small")
            continue

        # Select strongest signals
        n = 50
        top = cross_section_score.nlargest(n).index
        bottom = cross_section_score.nsmallest(n).index
        selected = top.union(bottom)

        print("Selected stocks:", len(selected))

        cross_section_score = cross_section_score.loc[selected]

        # Covariance
        cov_window = returns.loc[:date].iloc[-252:]

        lw = LedoitWolf()

        cov_est = pd.DataFrame(
            lw.fit(cov_window[selected]).covariance_,
            index=selected,
            columns=selected,
        )

        if cov_est.isnull().values.any():
            skips["cov_nan"] += 1
            print("Skip: covariance NaN")
            continue

        eigvals, eigvecs = np.linalg.eigh(cov_est.values)
        eigvals[eigvals < 0] = 0
        cov_psd = eigvecs @ np.diag(eigvals) @ eigvecs.T

        w, status = optimizer.optimizer(
            cross_section_score.values,
            cov_psd,
            prev_weights=prev_weights.loc[selected].values,
            max_turnover=0.2,
        )

        print("Optimizer status:", status)

        if status not in ["optimal", "optimal_inaccurate"]:
            skips["optimizer_fail"] += 1
            continue

        weights = pd.Series(w, index=selected)
        gross = np.abs(w).sum()

        print("Gross exposure:", gross)

        portfolio_weights.loc[date, selected] = weights
        prev_weights = weights.reindex(prices.columns).fillna(0)

        trades_executed += 1

    # -----------------------------
    # Portfolio returns
    # -----------------------------
    print("\nFORWARD FILLING WEIGHTS")
    portfolio_weights = portfolio_weights.replace(0, np.nan).ffill().fillna(0)

    print("Non-zero weights total:",
          (portfolio_weights != 0).sum().sum())

    portfolio_returns = (portfolio_weights.shift(1) * returns).sum(axis=1)
    portfolio_returns = portfolio_returns.fillna(0)

    # -----------------------------
    # Vol targeting
    # -----------------------------
    target_vol = 0.10

    realized_vol = portfolio_returns.rolling(63).std() * np.sqrt(252)
    scaling = (target_vol / realized_vol).clip(upper=3)

    portfolio_returns = portfolio_returns * scaling.shift(1)
    portfolio_returns = portfolio_returns.fillna(0)

    cumulative_returns = (1 + portfolio_returns).cumprod()

    # -----------------------------
    # Metrics
    # -----------------------------
    ir = metrics.information_ratio(portfolio_returns)

    print("\n==============================")
    print("FINAL DIAGNOSTICS")
    print("==============================")
    print("Trades executed:", trades_executed)
    print("Skip summary:", skips)
    print("Annual Return:", portfolio_returns.mean() * 252)
    print("Annual Vol:", portfolio_returns.std() * np.sqrt(252))
    print("Information Ratio:", ir)

    # -----------------------------
    # Plot
    # -----------------------------
    plt.figure(figsize=(10, 6))
    cumulative_returns.plot()
    plt.title("Cumulative Returns")
    plt.grid(True)
    plt.show()


if __name__ == "__main__":
    run_backtest()
