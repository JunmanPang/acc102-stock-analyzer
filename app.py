import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# Page configuration
st.set_page_config(page_title="Stock Monthly Return Analyzer", layout="wide")
st.title("Stock Monthly Return Analyzer")
st.markdown("""
This tool helps investors compare the monthly returns of two stocks.
Data comes from Yahoo Finance historical data. No credentials required.
""")

# =====================================================
# Data Loading
# =====================================================
@st.cache_data
def load_data():
    df = pd.read_csv("stock_data.csv", parse_dates=["date"])
    return df

df_all = load_data()
min_date = df_all['date'].min().date()
max_date = df_all['date'].max().date()

# =====================================================
# Helper Functions
# =====================================================
def get_returns(ticker, start_date, end_date):
    mask = (df_all['date'] >= pd.Timestamp(start_date)) & (df_all['date'] <= pd.Timestamp(end_date))
    df = df_all.loc[mask, ["date", ticker]].copy()
    df.columns = ["date", "monthly_return"]
    df = df.dropna()
    return df

def max_drawdown(returns_series):
    cum = (1 + returns_series).cumprod()
    running_max = cum.cummax()
    drawdown = (cum - running_max) / running_max
    return drawdown.min()

def correlation(r1, r2):
    return r1.corr(r2)

# =====================================================
# Sidebar
# =====================================================
st.sidebar.header("Settings")
available = df_all.columns.drop("date").tolist()
ticker1 = st.sidebar.selectbox("Choose first stock", available, index=0)
ticker2 = st.sidebar.selectbox("Choose second stock", available, index=1)

start_date = st.sidebar.date_input("Start date", value=min_date, min_value=min_date, max_value=max_date)
end_date = st.sidebar.date_input("End date", value=max_date, min_value=min_date, max_value=max_date)

# NEW: Data description box in sidebar
with st.sidebar.expander("ℹ️ About this data"):
    st.markdown(f"""
    - **Source:** Yahoo Finance (historical monthly returns)
    - **Tickers available:** {', '.join(available)}
    - **Date range:** {min_date} to {max_date}
    - **Metric:** Monthly return calculated from adjusted close prices
    """)

# =====================================================
# Main Analysis
# =====================================================
if st.sidebar.button("Analyze"):
    if start_date > end_date:
        st.warning("Start date must be before end date. Swapping automatically.")
        start_d, end_d = end_date, start_date
    else:
        start_d, end_d = start_date, end_date

    df1 = get_returns(ticker1, start_d, end_d)
    df2 = get_returns(ticker2, start_d, end_d)

    merged = df1.merge(df2, on="date", suffixes=("_1", "_2"))
    merged["cum_return_1"] = (1 + merged["monthly_return_1"]).cumprod() - 1
    merged["cum_return_2"] = (1 + merged["monthly_return_2"]).cumprod() - 1

    # =====================================================
    # Summary Cards (NEW: with trend arrows)
    # =====================================================
    st.divider()
    st.subheader("Summary")
    mean1 = df1['monthly_return'].mean()
    mean2 = df2['monthly_return'].mean()
    cum1 = merged["cum_return_1"].iloc[-1]
    cum2 = merged["cum_return_2"].iloc[-1]

    arrow1 = "↑" if mean1 >= 0 else "↓"
    arrow2 = "↑" if mean2 >= 0 else "↓"

    col1, col2, col3, col4 = st.columns(4)
    col1.metric(f"{ticker1} Mean Monthly Return", f"{mean1:.4f}", delta=f"{arrow1} Positive" if mean1 >= 0 else f"{arrow2} Negative")
    col2.metric(f"{ticker2} Mean Monthly Return", f"{mean2:.4f}", delta=f"{arrow2} Positive" if mean2 >= 0 else f"{arrow2} Negative")
    col3.metric(f"{ticker1} Cumulative Return", f"{cum1*100:.2f}%")
    col4.metric(f"{ticker2} Cumulative Return", f"{cum2*100:.2f}%")

    # =====================================================
    # Tabs
    # =====================================================
    tab1, tab2, tab3 = st.tabs(["📈 Return Trends", "📊 Distribution & Stats", "📋 Raw Data"])

    with tab1:
        st.divider()
        st.subheader("Monthly Return Comparison")

        # Color-coded bars for positive/negative returns
        colors1 = ['#2ca02c' if r >= 0 else '#d62728' for r in df1['monthly_return']]
        colors2 = ['#1f77b4' if r >= 0 else '#d62728' for r in df2['monthly_return']]

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.bar(df1['date'], df1['monthly_return'], color=colors1, alpha=0.7, label=ticker1, width=20)
        ax.bar(df2['date'], df2['monthly_return'], color=colors2, alpha=0.5, label=ticker2, width=10)
        ax.axhline(0, color='black', linewidth=1)
        ax.set_title(f"Monthly Returns: {ticker1} vs {ticker2}", fontweight='bold')
        ax.set_xlabel("Date")
        ax.set_ylabel("Monthly Return")
        ax.legend()
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)

        st.subheader("Cumulative Return Comparison")
        fig2, ax2 = plt.subplots(figsize=(10, 5))
        ax2.plot(merged["date"], merged["cum_return_1"] * 100, label=ticker1, color='#2ca02c', linewidth=2)
        ax2.plot(merged["date"], merged["cum_return_2"] * 100, label=ticker2, color='#1f77b4', linewidth=2)
        ax2.axhline(0, color='black', linewidth=1)
        ax2.fill_between(merged["date"], 0, merged["cum_return_1"] * 100, alpha=0.1, color='#2ca02c')
        ax2.fill_between(merged["date"], 0, merged["cum_return_2"] * 100, alpha=0.1, color='#1f77b4')
        ax2.set_title(f"Cumulative Return (%) : {ticker1} vs {ticker2}", fontweight='bold')
        ax2.set_xlabel("Date")
        ax2.set_ylabel("Cumulative Return (%)")
        ax2.legend()
        ax2.spines['top'].set_visible(False)
        ax2.spines['right'].set_visible(False)
        ax2.grid(True, alpha=0.3)
        st.pyplot(fig2)

    with tab2:
        st.divider()
        st.subheader("Return Distribution")
        fig3, ax3 = plt.subplots(figsize=(10, 5))
        # Use density=True to normalise both distributions
        ax3.hist(df1["monthly_return"], bins=20, alpha=0.4, label=ticker1, edgecolor="white", 
                 color='#2ca02c', density=True)
        ax3.hist(df2["monthly_return"], bins=20, alpha=0.3, label=ticker2, edgecolor="white", 
                 color='#1f77b4', density=True)
        
        # Overlay smooth density curves
        from scipy.stats import gaussian_kde
        x_range = np.linspace(min(df1['monthly_return'].min(), df2['monthly_return'].min()) - 0.05,
                              max(df1['monthly_return'].max(), df2['monthly_return'].max()) + 0.05, 200)
        kde1 = gaussian_kde(df1['monthly_return'])
        kde2 = gaussian_kde(df2['monthly_return'])
        ax3.plot(x_range, kde1(x_range), color='#2ca02c', linewidth=2, label=f'{ticker1} density')
        ax3.plot(x_range, kde2(x_range), color='#1f77b4', linewidth=2, label=f'{ticker2} density')
        
        ax3.axvline(0, color='black', linewidth=1, linestyle='--')
        ax3.set_title("Distribution of Monthly Returns", fontweight='bold')
        ax3.set_xlabel("Monthly Return")
        ax3.set_ylabel("Density")
        ax3.legend()
        ax3.spines['top'].set_visible(False)
        ax3.spines['right'].set_visible(False)
        ax3.grid(True, alpha=0.3)
        st.pyplot(fig3)

        st.subheader("Key Statistics")
        stats = {
            "Metric": [
                "Mean Monthly Return",
                "Monthly Volatility (Std)",
                "Max Monthly Gain",
                "Max Monthly Loss",
                "Cumulative Return",
                "Sharpe Ratio (approx)",
                "Skewness",
                "Kurtosis",
                "Max Drawdown",
                "Correlation"
            ],
            ticker1: [
                f"{df1['monthly_return'].mean():.4f}",
                f"{df1['monthly_return'].std():.4f}",
                f"{df1['monthly_return'].max():.4f}",
                f"{df1['monthly_return'].min():.4f}",
                f"{merged['cum_return_1'].iloc[-1]*100:.2f}%",
                f"{df1['monthly_return'].mean() / df1['monthly_return'].std() * np.sqrt(12):.2f}",
                f"{df1['monthly_return'].skew():.2f}",
                f"{df1['monthly_return'].kurtosis():.2f}",
                f"{max_drawdown(df1['monthly_return'])*100:.2f}%",
                f"{correlation(df1['monthly_return'], df2['monthly_return']):.2f}"
            ],
            ticker2: [
                f"{df2['monthly_return'].mean():.4f}",
                f"{df2['monthly_return'].std():.4f}",
                f"{df2['monthly_return'].max():.4f}",
                f"{df2['monthly_return'].min():.4f}",
                f"{merged['cum_return_2'].iloc[-1]*100:.2f}%",
                f"{df2['monthly_return'].mean() / df2['monthly_return'].std() * np.sqrt(12):.2f}",
                f"{df2['monthly_return'].skew():.2f}",
                f"{df2['monthly_return'].kurtosis():.2f}",
                f"{max_drawdown(df2['monthly_return'])*100:.2f}%",
                ""
            ]
        }
        stats_df = pd.DataFrame(stats)
        st.dataframe(stats_df, use_container_width=True, hide_index=True)

        # Better insight wording with concrete takeaways
        st.markdown("---")
        st.subheader("Analyst's Take")
        higher_vol_ticker = ticker1 if df1['monthly_return'].std() > df2['monthly_return'].std() else ticker2
        lower_vol_ticker = ticker2 if higher_vol_ticker == ticker1 else ticker1
        higher_ret_ticker = ticker1 if cum1 > cum2 else ticker2

        st.markdown(f"""
        **Key takeaways from the selected period ({start_d} to {end_d}):**

        - **Risk:** {higher_vol_ticker} showed **higher volatility** than {lower_vol_ticker}, making it the riskier bet.
        - **Return:** {higher_ret_ticker} delivered a **higher cumulative return** of **{max(cum1, cum2)*100:.2f}%** over the period.
        - **Downside risk:** The worst monthly loss for {ticker1} was **{df1['monthly_return'].min():.4f}**; for {ticker2} it was **{df2['monthly_return'].min():.4f}**.
        - **Diversification:** The return correlation between the two stocks is **{correlation(df1['monthly_return'], df2['monthly_return']):.2f}** {'— low enough to offer diversification benefits.' if abs(correlation(df1['monthly_return'], df2['monthly_return'])) < 0.7 else '— fairly high, suggesting limited diversification benefit.'}
        - **Worst peak-to-trough decline (Max Drawdown):** {ticker1}: **{max_drawdown(df1['monthly_return'])*100:.2f}%**, {ticker2}: **{max_drawdown(df2['monthly_return'])*100:.2f}%**.
        """)

    with tab3:
        st.divider()
        st.subheader("Sorted Monthly Returns (Raw Data)")
        display = merged[["date", "monthly_return_1", "monthly_return_2", "cum_return_1", "cum_return_2"]].copy()
        display["date"] = display["date"].dt.strftime("%Y-%m")
        display.columns = ["Year-Month", f"{ticker1} Return", f"{ticker2} Return", f"{ticker1} Cum", f"{ticker2} Cum"]
        st.dataframe(display.sort_values("Year-Month", ascending=False), use_container_width=True, hide_index=True)

        csv = display.to_csv(index=False)
        st.download_button(
            label="Download data as CSV",
            data=csv,
            file_name=f"{ticker1}_{ticker2}_returns.csv",
            mime="text/csv"
        )