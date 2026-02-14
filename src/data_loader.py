import hashlib
import os
from typing import List

import pandas as pd
import yfinance as yf

from src.config import CACHE_DIR, END, LOGGER, START


def load_price_file(path):
    """
    Loads price data from a local CSV file.
    """
    LOGGER.info(f"Loading price file from {path}")
    df = pd.read_csv(path, parse_dates=["date"])
    df.set_index(["date", "ticker"], inplace=True)
    return df


def get_universe_prices(path):
    """
    Returns pivoted price table (dates x tickers) from a local CSV file.
    """
    LOGGER.info(f"Getting universe prices from {path}")
    df = load_price_file(path)
    prices = df["adj_close"].unstack(1)
    return prices


def _generate_cache_filename(tickers: List[str], start_date: str, end_date: str) -> str:
    """Generates a unique filename for the cached data."""
    hash_input = f"{','.join(sorted(tickers))}_{start_date}_{end_date}"
    hashed_name = hashlib.md5(hash_input.encode("utf-8")).hexdigest()
    return os.path.join(CACHE_DIR, f"yf_data_{hashed_name}.pkl")


def download_yf_data(
    tickers: List[str],
    start_date: str = START,
    end_date: str = END,
    use_cache: bool = True,
) -> pd.DataFrame:
    """
    Downloads historical stock data from Yahoo Finance with caching.

    Args:
        tickers (list[str]): List of stock tickers to download.
        start_date (str): Start date for data download (YYYY-MM-DD).
        end_date (str): End date for data download (YYYY-MM-DD).
        use_cache (bool): Whether to use or save to cache.

    Returns:
        pd.DataFrame: A DataFrame containing the historical adjusted close prices
                      for the specified tickers and date range.
                      DataFrame is multi-indexed by (Date, Ticker).
    """
    cache_file = _generate_cache_filename(tickers, start_date, end_date)

    if use_cache and os.path.exists(cache_file):
        try:
            df = pd.read_pickle(cache_file)
            LOGGER.info(f"Loaded {len(tickers)} tickers from cache: {cache_file}")
            return df
        except Exception as e:
            LOGGER.warning(
                f"Failed to load data from cache {cache_file}: {e}. Attempting download."
            )
            # If cache is corrupted, proceed to download

    LOGGER.info(
        f"Downloading {len(tickers)} tickers for {start_date} to {end_date} from Yahoo Finance..."
    )
    try:
        # yf.download can return a multi-index DataFrame if multiple tickers
        data = yf.download(
            tickers,
            start=start_date,
            end=end_date,
            group_by="ticker",
            auto_adjust=True,  # Get adjusted close prices
            progress=False,  # Suppress yfinance progress bar
        )

        # Flatten the MultiIndex columns if present and keep only 'Close' or 'Adj Close'
        if isinstance(data.columns, pd.MultiIndex):
            # Select only 'Close' or 'Adj Close'
            adj_close_data = data.xs(
                "Close", level=1, axis=1
            )  # yfinance uses 'Close' when auto_adjust=True
            adj_close_data.columns.name = "ticker"
            df_melted = adj_close_data.stack().to_frame(name="adj_close")
            df_melted.index.names = ["date", "ticker"]
        else:  # Single ticker case, already flat
            df_melted = data["Close"].to_frame(name="adj_close")
            df_melted.index.names = ["date"]
            df_melted = df_melted.reset_index().set_index(
                ["date", "ticker"]
            )  # Re-index for consistency with multi-ticker format

        if use_cache:
            os.makedirs(CACHE_DIR, exist_ok=True)
            df_melted.to_pickle(cache_file)
            LOGGER.info(f"Saved downloaded data to cache: {cache_file}")

        return df_melted
    except Exception as e:
        LOGGER.error(f"Error downloading data for tickers {tickers}: {e}")
        return pd.DataFrame()  # Return empty DataFrame on error


if __name__ == "__main__":
    # Example usage:
    test_tickers = ["AAPL", "MSFT", "GOOG"]
    LOGGER.info("--- Testing download_yf_data (cached) ---")
    df_cached = download_yf_data(
        test_tickers, start_date="2022-01-01", end_date="2023-01-01", use_cache=True
    )
    if not df_cached.empty:
        LOGGER.info(f"Downloaded/Cached data head:\n{df_cached.head()}")

    LOGGER.info("--- Testing download_yf_data (no cache, force re-download) ---")
    df_no_cache = download_yf_data(
        test_tickers, start_date="2022-01-01", end_date="2023-01-01", use_cache=False
    )
    if not df_no_cache.empty:
        LOGGER.info(f"Force downloaded data head:\n{df_no_cache.head()}")
