import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from analysis.metrics import calc_performance, calc_monthly_returns


def line_chart(data: dict[str, pd.DataFrame]) -> go.Figure:
    """Retorno acumulado normalizado (base 100) para múltiplos ativos."""
    fig = go.Figure()
    for label, df in data.items():
        if df.empty:
            continue
        perf = calc_performance(df)
        fig.add_trace(go.Scatter(x=perf.index, y=perf.values, mode="lines", name=label))
    fig.update_layout(
        title="Desempenho Acumulado (Base 100)",
        xaxis_title="Data",
        yaxis_title="Valor (Base 100)",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return fig


def candlestick_chart(df: pd.DataFrame, label: str) -> go.Figure:
    fig = go.Figure(
        go.Candlestick(
            x=df.index,
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name=label,
        )
    )
    fig.update_layout(
        title=f"Candlestick — {label}",
        xaxis_title="Data",
        yaxis_title="Preço (R$)",
        xaxis_rangeslider_visible=False,
    )
    return fig


def price_line_chart(data: dict[str, pd.DataFrame]) -> go.Figure:
    """Preço de fechamento absoluto para múltiplos ativos (eixos individuais)."""
    fig = go.Figure()
    for label, df in data.items():
        if df.empty:
            continue
        fig.add_trace(go.Scatter(x=df.index, y=df["Close"], mode="lines", name=label))
    fig.update_layout(
        title="Cotação — Preço de Fechamento",
        xaxis_title="Data",
        yaxis_title="Preço",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return fig


def dividends_bar(dividends: pd.Series, label: str) -> go.Figure:
    fig = go.Figure(
        go.Bar(x=dividends.index, y=dividends.values, name=label)
    )
    fig.update_layout(
        title=f"Dividendos Pagos — {label}",
        xaxis_title="Data Ex-Dividendo",
        yaxis_title="Valor (R$)",
    )
    return fig


def heatmap_returns(data: dict[str, pd.DataFrame]) -> go.Figure:
    """Heatmap de retornos mensais: linhas = meses, colunas = ativos."""
    frames = {}
    for label, df in data.items():
        if df.empty:
            continue
        monthly = calc_monthly_returns(df)
        monthly.index = monthly.index.strftime("%Y-%m")
        frames[label] = monthly

    if not frames:
        return go.Figure()

    combined = pd.DataFrame(frames).sort_index()
    fig = go.Figure(
        go.Heatmap(
            z=combined.values.T,
            x=combined.index.tolist(),
            y=combined.columns.tolist(),
            colorscale="RdYlGn",
            zmid=0,
            text=combined.values.T.round(2),
            texttemplate="%{text}%",
            hovertemplate="Mês: %{x}<br>Ativo: %{y}<br>Retorno: %{z:.2f}%<extra></extra>",
        )
    )
    fig.update_layout(
        title="Retornos Mensais (%)",
        xaxis_title="Mês",
        yaxis_title="Ativo",
    )
    return fig
