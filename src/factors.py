from abc import ABC, abstractmethod

import numpy as np
import pandas as pd

from src.config import LOGGER


# =========================================================
# Base Factor Class
# =========================================================
class BaseFactor(ABC):
    """
    Abstract base class for all alpha factors.
    Provides a standardized interface for factor computation.
    """

    def __init__(self, name: str):
        self.name = name
        LOGGER.info(f"Initializing factor: {self.name}")

    @abstractmethod
    def compute(self, data: dict) -> pd.DataFrame:
        """
        Computes factor values.

        Args:
            data (dict): dictionary containing required matrices
                         e.g. {"prices": DataFrame, "volume": DataFrame}

        Returns:
            pd.DataFrame: factor values (date × ticker)
        """
        pass


# =========================================================
# Momentum Factor
# =========================================================
class Momentum(BaseFactor):
    """
    Computes 12-1 momentum style factor.
    """

    def __init__(self, lookback: int = 252, skip: int = 21):
        super().__init__(f"Momentum_{lookback}_{skip}")
        self.lookback = lookback
        self.skip = skip

    def compute(self, data: dict) -> pd.DataFrame:
        if "prices" not in data:
            LOGGER.error(f"{self.name} requires 'prices'")
            raise ValueError("Missing 'prices' in factor input")

        prices = data["prices"]

        LOGGER.debug(
            f"Computing {self.name} with lookback={self.lookback}, skip={self.skip}"
        )

        momentum = prices.pct_change(self.lookback).shift(self.skip)

        return momentum


# =========================================================
# Illiquidity Factor
# =========================================================
class Illiquidity(BaseFactor):
    """
    Computes Amihud-style illiquidity proxy.
    """

    def __init__(self, rolling_window: int = 21):
        super().__init__(f"Illiquidity_{rolling_window}")
        self.rolling_window = rolling_window

    def compute(self, data: dict) -> pd.DataFrame:
        if "prices" not in data or "volume" not in data:
            LOGGER.error(f"{self.name} requires 'prices' and 'volume'")
            raise ValueError("Missing required inputs")

        prices = data["prices"]
        volume = data["volume"]

        LOGGER.debug(
            f"Computing {self.name} with rolling_window={self.rolling_window}"
        )

    # ==============================
    # Compute returns
    # ==============================
        returns = prices.pct_change()

    # ==============================
    # Debug raw inputs
    # ==============================
        print("\n[ILLIQ DEBUG]")
        print("Volume non-null:", volume.notna().sum().sum())
        print("Volume zeros:", (volume == 0).sum().sum())
        print("Returns non-null:", returns.notna().sum().sum())

    # ==============================
    # Clean volume
    # ==============================
        volume = volume.replace(0, np.nan)
        volume = volume.ffill()

    # ==============================
    # Align data
    # ==============================
        returns, volume = returns.align(volume, join="inner")

    # ==============================
    # Compute Amihud Illiquidity
    # ==============================
        illiq = returns.abs() / volume
        illiq = illiq.replace([np.inf, -np.inf], np.nan)
        illiq = illiq.rolling(self.rolling_window).mean()

    # ==============================
    # Debug output
    # ==============================
        print("Illiquidity non-null:", illiq.notna().sum().sum())

        return illiq



# =========================================================
# FUNCTION WRAPPERS (COMPATIBLE WITH YOUR BACKTEST.PY)
# =========================================================
def momentum(prices: pd.DataFrame,
             lookback: int = 252,
             skip: int = 21) -> pd.DataFrame:
    """
    Functional wrapper for backtest compatibility.
    Accepts prices matrix (date × ticker).
    """
    LOGGER.info("Running functional momentum factor")

    return prices.pct_change(lookback).shift(skip)


def illiquidity(volume: pd.DataFrame,
                prices: pd.DataFrame,
                window: int = 21) -> pd.DataFrame:
    """
    Functional wrapper for backtest compatibility.
    Accepts wide matrices.
    """
    LOGGER.info("Running functional illiquidity factor")

    returns = prices.pct_change()
    # Clean volume by forward-filling NaNs before calculating dollar volume
    volume = volume.replace(0, np.nan).ffill()

    dollar_volume = prices * volume

    # Align dataframes before element-wise operations
    returns, dollar_volume = returns.align(dollar_volume, join="inner")

    # Replace zero dollar volume with NaN to avoid division by zero
    dollar_volume = dollar_volume.replace(0, np.nan)

    illiq = returns.abs() / dollar_volume
    illiq = illiq.rolling(window).mean()

    return illiq


# =========================================================
# Example Test
# =========================================================
if __name__ == "__main__":

    dates = pd.date_range("2020-01-01", periods=300)
    tickers = ["AAA", "BBB", "CCC"]

    prices = pd.DataFrame(
        np.random.rand(300, 3) * 100 + 50,
        index=dates,
        columns=tickers,
    )

    volume = pd.DataFrame(
        np.random.rand(300, 3) * 1_000_000,
        index=dates,
        columns=tickers,
    )

    # OOP usage
    mom = Momentum()
    mom_factor = mom.compute({"prices": prices})

    illiq = Illiquidity()
    illiq_factor = illiq.compute({"prices": prices, "volume": volume})

    LOGGER.info(f"OOP Momentum sample:\n{mom_factor.tail()}")
    LOGGER.info(f"OOP Illiquidity sample:\n{illiq_factor.tail()}")

    # Functional usage
    mom_func = momentum(prices)
    illiq_func = illiquidity(volume, prices)

    LOGGER.info(f"Functional Momentum sample:\n{mom_func.tail()}")
    LOGGER.info(f"Functional Illiquidity sample:\n{illiq_func.tail()}")
