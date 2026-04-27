# Stock Monthly Return Analyzer

A Streamlit-based interactive tool for comparing the monthly returns of two US stocks.
Built for the ACC102 Mini Assignment (Track 4 – Interactive Data Analysis Tool).

## 1. Problem & User

Individual investors often struggle to quickly assess the relative risk and return
characteristics of different stocks. This tool allows users to select two stocks and
a custom date range, then instantly view return trends, volatility, drawdowns,
and correlation — all without writing a single line of code.

**Target audience:** Retail investors and finance students who want a quick,
visual comparison of historical monthly returns.

## 2. Data

- **Source:** Yahoo Finance (historical monthly returns)
- **Access date:** 25 April 2026
- **Tickers included:** AAPL, TSLA (more can be added by updating `stock_data.csv`)
- **Calculation:** Monthly return = (last adjusted close of month − first adjusted close of month) / first adjusted close of month
- **File:** `stock_data.csv` contains pre-calculated monthly returns for offline use

## 3. Methods (Python Workflow)

1. **Data loading:** `pandas.read_csv()` with date parsing
2. **Filtering:** Date range selection via Streamlit `date_input`, applied with boolean masks
3. **Transformation:** Cumulative return via `(1 + return).cumprod() - 1`
4. **Analysis:** Mean, standard deviation, skewness, kurtosis, Sharpe ratio (annualised), max drawdown, Pearson correlation
5. **Visualisation:** `matplotlib` bar charts (green/red for positive/negative returns), cumulative return area charts, density histograms with KDE overlay
6. **UI:** Streamlit with tabs, expandable sections, metric cards, and CSV download

## 4. Key Findings (example: AAPL vs TSLA, 2020–2024)

- TSLA shows **higher volatility** and **higher cumulative return** than AAPL
- AAPL has **lower maximum drawdown**, indicating greater downside resilience
- The return correlation is moderate, suggesting some diversification benefit
- TSLA experienced larger single-month extremes (both gains and losses)

## 5. Project Structure

| File | Description |
|------|-------------|
| `README.md` | Project documentation (problem, data, methods, findings) |
| `app.py` | Streamlit application with sidebar, tabs, and all visualisations |
| `notebook.ipynb` | Jupyter Notebook showing the step-by-step analytical workflow |
| `requirements.txt` | Python dependencies |
| `stock_data.csv` | Pre-processed monthly returns (AAPL & TSLA, 2020–2024) |

## 6. How to Run Locally

```bash
# 1. Clone the repository
git clone https://github.com/JunmanPang/acc102-stock-analyzer.git
cd acc102-stock-analyzer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
Note: All data is included as stock_data.csv. No network connection or API key is required.

7. Limitations & Next Steps

· Currently limited to AAPL and TSLA. Other tickers can be added by updating the CSV.
· Monthly returns are calculated from daily adjusted close prices; dividend adjustments are included but corporate actions may cause minor discrepancies.
· The Sharpe ratio uses a simplified calculation (no risk-free rate subtracted).
· Future improvements: add more tickers, incorporate benchmark comparison (e.g., S&P 500), deploy as a public Streamlit Cloud app, add rolling volatility and beta calculation.
