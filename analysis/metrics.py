import pandas as pd
import numpy as np


def calc_performance(df: pd.DataFrame) -> pd.Series:
    """Retorno acumulado diário (base 100)."""
    close = df["Close"].dropna()
    return (close / close.iloc[0]) * 100


def calc_cumulative_return(df: pd.DataFrame) -> float:
    """Retorno total no período em %."""
    close = df["Close"].dropna()
    if len(close) < 2:
        return 0.0
    return float((close.iloc[-1] / close.iloc[0] - 1) * 100)


def calc_volatility(df: pd.DataFrame) -> float:
    """Volatilidade anualizada em %."""
    close = df["Close"].dropna()
    daily_returns = close.pct_change().dropna()
    return float(daily_returns.std() * np.sqrt(252) * 100)


def calc_drawdown(df: pd.DataFrame) -> float:
    """Drawdown máximo no período em %."""
    close = df["Close"].dropna()
    rolling_max = close.cummax()
    drawdown = (close - rolling_max) / rolling_max * 100
    return float(drawdown.min())


def calc_monthly_returns(df: pd.DataFrame) -> pd.Series:
    """Retorno mensal (%) indexado por período mês/ano."""
    close = df["Close"].dropna()
    monthly = close.resample("ME").last()
    return monthly.pct_change().dropna() * 100


def calc_dividend_yield(dividends: pd.Series, df: pd.DataFrame) -> float:
    """Dividend yield estimado: soma dividendos / preço médio."""
    if dividends.empty:
        return 0.0
    close = df["Close"].dropna()
    avg_price = float(close.mean())
    if avg_price == 0:
        return 0.0
    return float(dividends.sum() / avg_price * 100)
