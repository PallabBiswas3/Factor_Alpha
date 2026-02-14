# Factor Alpha - Institutional Stat-Arb Research Engine

## Overview

This project implements a modular institutional-grade statistical arbitrage research pipeline designed for multi-factor equity strategies.

The system integrates alpha generation, covariance shrinkage, constrained portfolio optimization, and realistic backtesting with turnover control and volatility targeting.

---

## Architecture

Data Layer
    → Loads and preprocesses historical market data.

Feature Engineering
    → Computes returns, liquidity, and volatility features.

Factor Engine
    → Generates cross-sectional alpha signals such as:
        - Momentum
        - Illiquidity

Alpha Model
    → Applies cross-sectional z-score normalization and combines factors into a unified signal.

Risk Model
    → Uses Ledoit-Wolf shrinkage covariance estimation.
    → Ensures positive semi-definite covariance matrices.
    → Supports future beta and exposure modeling.

Portfolio Construction
    → Long-short optimizer with:
        - Turnover constraints
        - Risk penalties
        - Position limits

Backtest Engine
    → Monthly rebalance
    → Rolling 252-day covariance
    → Volatility targeting (~10%)
    → Signal lagging to prevent lookahead bias

Execution Simulation
    → Framework prepared for transaction cost and slippage modeling.

Analytics
    → Computes:
        - Annual Return
        - Volatility
        - Information Ratio
        - Drawdowns

---

## Current Strategy

Strategy Type:
    Cross-sectional momentum with risk-adjusted optimization.

Universe Selection:
    Top and bottom ranked securities by combined alpha score.

Portfolio:
    Dollar-neutral long-short structure with turnover control.

Risk Control:
    Ledoit-Wolf shrinkage covariance
    Eigenvalue clipping for PSD enforcement

---

## Running Pipeline

python run_pipeline.py

or

python -m src.backtest.engine

---

## Future Institutional Upgrades

- Beta neutralization
- Barra-style risk model
- Dynamic factor weighting
- Transaction cost modeling
- Slippage simulation
- Alpha decay modeling
- Regime detection
- Intraday execution layer
