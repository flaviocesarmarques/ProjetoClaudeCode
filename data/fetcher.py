import yfinance as yf
import pandas as pd

TICKERS = {
    "IBOV": "^BVSP",
    "PETR4": "PETR4.SA",
    "CSNA3": "CSNA3.SA",
}

NO_DIVIDENDS = {"IBOV"}


def get_data(ticker_label: str, start: str, end: str) -> pd.DataFrame:
    symbol = TICKERS[ticker_label]
    df = yf.download(symbol, start=start, end=end, auto_adjust=True, progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df.index = pd.to_datetime(df.index)
    return df


def get_dividends(ticker_label: str, start: str, end: str) -> pd.Series:
    if ticker_label in NO_DIVIDENDS:
        return pd.Series(dtype=float, name="Dividends")
    symbol = TICKERS[ticker_label]
    ticker = yf.Ticker(symbol)
    divs = ticker.dividends
    if divs.empty:
        return pd.Series(dtype=float, name="Dividends")
    divs.index = divs.index.tz_localize(None)
    mask = (divs.index >= start) & (divs.index <= end)
    return divs.loc[mask]
