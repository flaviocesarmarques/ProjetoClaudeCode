import streamlit as st
import pandas as pd
from data.fetcher import get_data, get_dividends, NO_DIVIDENDS
from analysis.metrics import (
    calc_cumulative_return,
    calc_volatility,
    calc_drawdown,
    calc_dividend_yield,
)
from charts.plotter import (
    line_chart,
    candlestick_chart,
    price_line_chart,
    dividends_bar,
    heatmap_returns,
)

st.set_page_config(page_title="Análise de Ações", page_icon="📈", layout="wide")
st.title("📈 Dashboard de Ações — IBOV, PETR4 e CSNA3")

# --- Sidebar ---
st.sidebar.header("Filtros")

periodo = st.sidebar.selectbox("Período", ["2025", "2026", "2025 e 2026"])
ativos_opcoes = ["IBOV", "PETR4", "CSNA3"]
ativos_sel = st.sidebar.multiselect("Ativos", ativos_opcoes, default=ativos_opcoes)

PERIODO_MAP = {
    "2025": ("2025-01-01", "2025-12-31"),
    "2026": ("2026-01-01", "2026-12-31"),
    "2025 e 2026": ("2025-01-01", "2026-12-31"),
}
start, end = PERIODO_MAP[periodo]

if not ativos_sel:
    st.warning("Selecione ao menos um ativo na sidebar.")
    st.stop()

# --- Carregamento de dados com cache ---
@st.cache_data(show_spinner="Carregando dados...")
def load_all(ativos, start, end):
    data, divs = {}, {}
    for a in ativos:
        data[a] = get_data(a, start, end)
        divs[a] = get_dividends(a, start, end)
    return data, divs

data, divs = load_all(tuple(ativos_sel), start, end)

# --- Abas ---
aba_cotacao, aba_grafico, aba_performance, aba_dividendos = st.tabs(
    ["Cotação", "Gráfico", "Performance", "Dividendos"]
)

# ================================================================
# ABA COTAÇÃO
# ================================================================
with aba_cotacao:
    st.subheader("Cotação — Últimas negociações")
    for ativo in ativos_sel:
        df = data[ativo]
        if df.empty:
            st.warning(f"Sem dados para {ativo} no período.")
            continue

        ultimo = df["Close"].iloc[-1]
        st.metric(label=f"{ativo} — Último fechamento", value=f"{ultimo:,.2f}")

        exibir = df[["Open", "High", "Low", "Close", "Volume"]].copy()
        exibir.index = exibir.index.strftime("%Y-%m-%d")
        exibir.columns = ["Abertura", "Máxima", "Mínima", "Fechamento", "Volume"]
        exibir = exibir.sort_index(ascending=False)
        st.dataframe(exibir, use_container_width=True)
        st.divider()

# ================================================================
# ABA GRÁFICO
# ================================================================
with aba_grafico:
    st.subheader("Gráfico de Preços")

    modo = st.radio(
        "Modo de visualização",
        ["Desempenho acumulado (Base 100)", "Preço absoluto", "Candlestick individual"],
        horizontal=True,
    )

    if modo == "Desempenho acumulado (Base 100)":
        fig = line_chart({a: data[a] for a in ativos_sel if not data[a].empty})
        st.plotly_chart(fig, use_container_width=True)

    elif modo == "Preço absoluto":
        fig = price_line_chart({a: data[a] for a in ativos_sel if not data[a].empty})
        st.plotly_chart(fig, use_container_width=True)

    else:
        ativo_cs = st.selectbox("Selecione o ativo", ativos_sel)
        df_cs = data[ativo_cs]
        if not df_cs.empty:
            st.plotly_chart(candlestick_chart(df_cs, ativo_cs), use_container_width=True)
        else:
            st.warning(f"Sem dados para {ativo_cs}.")

# ================================================================
# ABA PERFORMANCE
# ================================================================
with aba_performance:
    st.subheader("Performance no Período")

    rows = []
    for ativo in ativos_sel:
        df = data[ativo]
        if df.empty:
            continue
        rows.append({
            "Ativo": ativo,
            "Retorno Total (%)": round(calc_cumulative_return(df), 2),
            "Volatilidade Anualizada (%)": round(calc_volatility(df), 2),
            "Drawdown Máximo (%)": round(calc_drawdown(df), 2),
        })

    if rows:
        st.dataframe(pd.DataFrame(rows).set_index("Ativo"), use_container_width=True)

    st.divider()
    st.subheader("Retornos Mensais — Heatmap")
    fig_heat = heatmap_returns({a: data[a] for a in ativos_sel if not data[a].empty})
    st.plotly_chart(fig_heat, use_container_width=True)

# ================================================================
# ABA DIVIDENDOS
# ================================================================
with aba_dividendos:
    st.subheader("Dividendos")

    for ativo in ativos_sel:
        if ativo in NO_DIVIDENDS:
            st.info(f"**{ativo}** é um índice e não distribui dividendos.")
            continue

        df = data[ativo]
        d = divs[ativo]

        if d.empty:
            st.warning(f"Nenhum dividendo encontrado para {ativo} no período.")
            continue

        dy = calc_dividend_yield(d, df)
        col1, col2 = st.columns(2)
        col1.metric(f"{ativo} — Total pago (R$)", f"{d.sum():,.4f}")
        col2.metric(f"{ativo} — Dividend Yield est.", f"{dy:.2f}%")

        st.plotly_chart(dividends_bar(d, ativo), use_container_width=True)

        exibir_div = d.to_frame("Valor (R$)")
        exibir_div.index = exibir_div.index.strftime("%Y-%m-%d")
        exibir_div.index.name = "Data Ex-Dividendo"
        st.dataframe(exibir_div, use_container_width=True)
        st.divider()
