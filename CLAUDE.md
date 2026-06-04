# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Running the App

```powershell
# Activate virtual environment (Windows)
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run the Streamlit dashboard
streamlit run app.py
```

The app runs at `http://localhost:8501`.

## Architecture

A modular Streamlit financial dashboard for Brazilian assets (IBOV, PETR4, CSNA3) with a clean three-layer separation:

- **`data/fetcher.py`** — Downloads OHLCV and dividend data from yfinance. Maps display labels to Yahoo Finance ticker symbols (e.g., `PETR4` → `PETR4.SA`). IBOV is flagged as a no-dividend index.
- **`analysis/metrics.py`** — Pure financial calculations (cumulative return, annualized volatility at 252 days, max drawdown, monthly returns, dividend yield). No I/O — inputs and returns pandas structures.
- **`charts/plotter.py`** — Plotly visualizations (line chart, candlestick, price comparison, dividends bar, monthly returns heatmap). All charts use unified hover mode and `use_container_width=True`.
- **`app.py`** — Streamlit orchestration. Sidebar filters (period: 2025/2026/both, asset selection). Four tabs: Cotação, Gráfico, Performance, Dividendos. Uses `@st.cache_data` on data fetch calls.

**Data flow:** sidebar selection → `fetcher.py` (cached) → `metrics.py` → `charts/plotter.py` → Streamlit tabs.

## GitHub Repository

Repository: https://github.com/flaviocesarmarques/ProjetoClaudeCode

Auto-sync is configured via `.claude/settings.json`: every time Claude writes or edits a file, a `PostToolUse` hook automatically runs `git add -A`, commits with message `auto-sync: update files`, and pushes to `origin/main`.

## Key Conventions

- UI and variable labels are in Portuguese.
- Time range is hardcoded to 2025–2026 in `fetcher.py`.
- No test suite or linting configuration is present.
- The `.venv/` directory is the local virtual environment — do not modify it directly.
