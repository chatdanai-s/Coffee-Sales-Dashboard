import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Coffee Vending Machine Dashboard (Mar 2024 - Mar 2025)", layout="wide", initial_sidebar_state="collapsed")

# ── Palette ───────────────────────────────────────────────────────────────────
BLUE    = "#2563EB"
TEAL    = "#0891B2"
GREEN   = "#16A34A"
ORANGE  = "#EA580C"
PURPLE  = "#7C3AED"
AMBER   = "#D97706"
RED     = "#DC2626"
CHART_H = 240
C       = "₴"
PRODUCT_COLORS = [BLUE, TEAL, GREEN, ORANGE, PURPLE, AMBER, RED, "#DB2777"]

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  .stApp { background-color: #e8eaed; }

  /* Push content below Streamlit's top bar */
  .block-container {
    padding: 3.2rem 1.2rem 0.4rem 1.2rem !important;
  }

  .dash-title {
    font-size: 1.55rem;
    font-weight: 800;
    color: #0f172a;
    margin: 0 0 8px 0;
    line-height: 1.2;
  }

  /* Cards */
  .card {
    background: #ffffff;
    border-radius: 10px;
    padding: 10px 14px 8px 14px;
    margin-bottom: 6px;
    height: 100%;
  }
  .card-title {
    font-size: 1.0rem;
    font-weight: 700;
    color: #1a3a5c;
    margin: 0 0 4px 0;
  }

  /* KPI tiles */
  div[data-testid="metric-container"] {
    background: #ffffff;
    border-radius: 8px;
    padding: 8px 10px !important;
  }
  div[data-testid="metric-container"] label p {
    font-size: 0.8rem !important;
    color: #555 !important;
    line-height: 1.25 !important;
    white-space: normal !important;
  }
  div[data-testid="metric-container"] div[data-testid="metric-value"] div {
    font-size: 1.45rem !important;
    font-weight: 800 !important;
    line-height: 1.15 !important;
    word-break: break-word !important;
    white-space: normal !important;
  }
  div[data-testid="metric-container"] [data-testid="metric-delta"] {
    font-size: 0.75rem !important;
  }
  div[data-testid="metric-container"] div[data-testid="metric-delta"] svg { display: none; }

  /* Radio */
  div[data-baseweb="radio"] { gap: 0px !important; margin-bottom: 2px !important; }
  div[data-baseweb="radio"] label { font-size: 0.9rem !important; padding: 1px 5px !important; }

  /* Slider */
  div[data-testid="stSlider"] label p { font-size: 0.9rem !important; }
  div[data-testid="stSlider"] { margin: 2px 0 4px 0 !important; }

  /* Caption */
  div[data-testid="caption"] p { font-size: 0.82rem !important; color: #555; margin-top: 2px; }

  /* Columns */
  div[data-testid="column"] { padding: 0 4px !important; }

  /* Plotly */
  div[data-testid="stPlotlyChart"] { margin: 0 !important; padding: 0 !important; }

  /* General */
  html, body, p, span { font-size: 14px; }
</style>
""", unsafe_allow_html=True)

# ── Load & prep ───────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("./data/vending_machine_1.csv")
    df["datetime"] = pd.to_datetime(df["datetime"])
    df["date"]     = pd.to_datetime(df["date"])
    df["hour"]     = df["datetime"].dt.hour
    df["weekday"]  = df["datetime"].dt.day_name()
    df["month_dt"] = df["datetime"].dt.to_period("M").apply(lambda r: r.start_time)
    df["quarter"]  = "Q" + df["datetime"].dt.quarter.astype(str) + " " + df["datetime"].dt.year.astype(str)
    df["week"]     = df["datetime"].dt.to_period("W").apply(lambda r: r.start_time)
    return df

df = load_data()
WEEKDAY_ORDER = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]

def base_layout(h=CHART_H):
    return dict(height=h, margin=dict(t=6, b=6, l=44, r=10),
                font=dict(size=13), plot_bgcolor="white", paper_bgcolor="white")

# ── Slider: top of page, before segmentation ─────────────────────────────────
st.markdown('<p class="dash-title">Vending Machine Sales Dashboard</p>', unsafe_allow_html=True)

# Thin control bar: slider inline with KPIs area
ctrl_col, _ = st.columns([2, 4])
with ctrl_col:
    min_visits = st.slider("'Regular' customer = at least N visits total", 2, 20, 5, key="reg_slider")

# ── Customer segmentation ─────────────────────────────────────────────────────
cv_all = df.groupby("card")["money"].agg(["count","sum"]).reset_index()
cv_all.columns = ["card","visits","revenue"]
regular_cards  = set(cv_all[cv_all["visits"] >= min_visits]["card"])
one_time_cards = set(cv_all[cv_all["visits"] <  min_visits]["card"])
df["customer_type"] = np.where(df["card"].isin(regular_cards), "Regular", "One-Time / Rare")
reg_df = df[df["customer_type"] == "Regular"]
one_df = df[df["customer_type"] == "One-Time / Rare"]

# ── KPI computations ──────────────────────────────────────────────────────────
total_rev    = df["money"].sum()
total_orders = len(df)
aov          = total_rev / total_orders
top_product  = df.groupby("coffee_name")["money"].sum().idxmax()
top3_share   = df.groupby("coffee_name")["money"].sum().nlargest(3).sum() / total_rev * 100
reg_rev      = reg_df["money"].sum()
reg_pct_cust = len(regular_cards) / len(cv_all) * 100
reg_rev_pct  = reg_rev / total_rev * 100

reg_monthly_avg = (reg_df.groupby(["month_dt","card"])["money"].sum()
                   .reset_index().groupby("month_dt")["money"].mean())
slope_reg, _  = np.polyfit(np.arange(len(reg_monthly_avg)), reg_monthly_avg.values, 1)
reg_trend_lbl = "Spending More" if slope_reg > 0 else "Spending Less"

monthly_rev   = df.groupby("month_dt")["money"].sum()
slope_rev, _  = np.polyfit(np.arange(len(monthly_rev)), monthly_rev.values, 1)
rev_direction = "Growing" if slope_rev > 0 else "Declining"

# ── KPI banner ────────────────────────────────────────────────────────────────
k1,k2,k3,k4,k5,k6 = st.columns(6)
k1.metric("Total Revenue",    f"{C}{total_rev:,.0f}")
k2.metric("Total Orders",     f"{total_orders:,}")
k3.metric("Avg Order Value",  f"{C}{aov:.2f}")
k4.metric("Top Product",      top_product)
k5.metric(
    f"Regular Customers (≥{min_visits} visits)",
    f"{reg_pct_cust:.1f}%\nof customers"
)
k6.metric(
    "Regulars' Revenue Share",
    f"{reg_rev_pct:.1f}%\nof total rev"
)

st.markdown("<div style='margin:4px 0 2px'></div>", unsafe_allow_html=True)

# ── Row 1: Revenue & Growth | Time Patterns ───────────────────────────────────
col_rev, col_time = st.columns([3, 2])

with col_rev:
    st.markdown('<div class="card"><p class="card-title">Revenue & Growth</p>', unsafe_allow_html=True)
    rv1, rv2 = st.columns(2)
    gran   = rv1.radio("Granularity", ["Weekly","Monthly"], horizontal=True, key="gran")
    metric = rv2.radio("Metric", [f"Revenue ({C})","Orders"], horizontal=True, key="rmetric")
    period_col = "week" if gran == "Weekly" else "month_dt"
    rev_ts = df.groupby(period_col).agg(Revenue=("money","sum"), Orders=("money","count")).reset_index()
    rev_ts.rename(columns={"Revenue": f"Revenue ({C})"}, inplace=True)
    rev_ts.columns = list(rev_ts.columns[:1]) + [f"Revenue ({C})", "Orders"]
    x_num = np.arange(len(rev_ts))
    sl, ic = np.polyfit(x_num, rev_ts[metric], 1)
    trend = sl * x_num + ic
    fig = go.Figure()
    fig.add_bar(x=rev_ts.iloc[:,0], y=rev_ts[metric], marker_color=BLUE)
    fig.add_scatter(x=rev_ts.iloc[:,0], y=trend, mode="lines",
                    line=dict(color=RED, dash="dash", width=2), showlegend=False)
    fig.add_annotation(xref="paper", yref="paper", x=0.01, y=0.96,
                       text=f"Trend: {'Growing ▲' if sl>0 else 'Declining ▼'}",
                       showarrow=False, font=dict(size=14, color=RED),
                       bgcolor="rgba(255,255,255,0.85)")
    fig.update_layout(**base_layout(), showlegend=False,
                      yaxis_title=f"Revenue ({C})" if "Revenue" in metric else "Orders")
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col_time:
    st.markdown('<div class="card"><p class="card-title">Time Patterns</p>', unsafe_allow_html=True)
    pattern = st.radio("View", ["Hourly","Weekday","Quarter"], horizontal=True, key="tpat")
    if pattern == "Hourly":
        g = df.groupby("hour")["money"].sum().reset_index()
        g.columns = ["Hour of Day", f"Revenue ({C})"]
        fig = px.bar(g, x="Hour of Day", y=f"Revenue ({C})", color_discrete_sequence=[GREEN])
    elif pattern == "Weekday":
        g = df.groupby("weekday")["money"].sum().reindex(WEEKDAY_ORDER).reset_index()
        g.columns = ["Weekday", f"Revenue ({C})"]
        fig = px.bar(g, x="Weekday", y=f"Revenue ({C})", color_discrete_sequence=[PURPLE])
    else:
        qtr_order = sorted(df["quarter"].unique(), key=lambda q: (int(q.split()[1]), int(q[1])))
        # Remove Q1 2024 — partial quarter, misleading
        qtr_order = [q for q in qtr_order if q != "Q1 2024"]
        g = df[df["quarter"].isin(qtr_order)].groupby("quarter")["money"].sum().reindex(qtr_order).reset_index()
        g.columns = ["Quarter", f"Revenue ({C})"]
        fig = px.bar(g, x="Quarter", y=f"Revenue ({C})", color_discrete_sequence=[ORANGE])
    fig.update_layout(**base_layout())
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<div style='margin:2px 0'></div>", unsafe_allow_html=True)

# ── Row 2: Products | Customer Intelligence | Regular Breakdown ───────────────
col_prod, col_cust, col_reg = st.columns([2, 3, 2])

with col_prod:
    st.markdown('<div class="card"><p class="card-title">Product Performance</p>', unsafe_allow_html=True)
    pview = st.radio("View", ["Revenue Rank","Monthly Fads"], horizontal=True, key="pview")
    if pview == "Revenue Rank":
        g = df.groupby("coffee_name")["money"].sum().sort_values(ascending=True).reset_index()
        g.columns = ["Product", f"Revenue ({C})"]
        # Assign a distinct color per product
        colors = PRODUCT_COLORS[:len(g)][::-1]
        fig = go.Figure(go.Bar(
            x=g[f"Revenue ({C})"], y=g["Product"], orientation="h",
            marker_color=colors
        ))
        fig.update_layout(**base_layout(), yaxis_title=None, xaxis_title=f"Revenue ({C})")
        st.plotly_chart(fig, use_container_width=True)
    else:
        g = df.groupby(["month_dt","coffee_name"])["money"].sum().reset_index()
        g["Share (%)"] = g.groupby("month_dt")["money"].transform(lambda x: x / x.sum() * 100)
        pivot = g.pivot(index="coffee_name", columns="month_dt", values="Share (%)").fillna(0)
        pivot.columns = [c.strftime("%b %Y") for c in pivot.columns]
        fig = px.imshow(pivot, color_continuous_scale="RdYlGn", aspect="auto",
                        labels={"color":"Rev Share (%)"})
        fig.update_layout(**base_layout(), xaxis_tickangle=-45, coloraxis_showscale=False)
        fig.update_xaxes(title=None); fig.update_yaxes(title=None)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Darker green = dominant product that month. Red = low share.")
    st.markdown('</div>', unsafe_allow_html=True)

with col_cust:
    st.markdown('<div class="card"><p class="card-title">Customer Intelligence</p>', unsafe_allow_html=True)
    cview = st.radio("View",
        ["Top Customers by Revenue", "Revenue: Regular vs One-Time", f"Avg Monthly Spend per Regular"],
        horizontal=True, key="cview")

    if cview == "Top Customers by Revenue":
        g = df.groupby("card")["money"].sum().sort_values(ascending=False).head(15).reset_index()
        g.columns = ["Customer", f"Total Revenue ({C})"]
        g["Customer"] = g["Customer"].str.replace("ANON-","#")
        # Color bars by rank: gradient from ORANGE to BLUE
        bar_colors = px.colors.sample_colorscale("Teal", [i/len(g) for i in range(len(g))])[::-1]
        fig = go.Figure(go.Bar(x=g["Customer"], y=g[f"Total Revenue ({C})"],
                               marker_color=bar_colors))
        fig.update_layout(**base_layout(), xaxis_tickangle=-35, xaxis_title=None,
                          yaxis_title=f"Total Revenue ({C})")
        st.plotly_chart(fig, use_container_width=True)

    elif cview == "Revenue: Regular vs One-Time":
        g = df.groupby(["month_dt","customer_type"])["money"].sum().reset_index()
        g.columns = ["Month","Customer Type",f"Revenue ({C})"]
        fig = px.bar(g, x="Month", y=f"Revenue ({C})", color="Customer Type",
                     barmode="stack",
                     color_discrete_map={"Regular": BLUE, "One-Time / Rare": ORANGE})
        fig.update_layout(**base_layout(),
                          legend=dict(orientation="h", y=1.04, x=0, font=dict(size=12)))
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"'Regular' = ≥{min_visits} total visits. Blue = regular revenue, orange = one-time/rare.")

    else:
        avg = (reg_df.groupby(["month_dt","card"])["money"].sum()
               .reset_index().groupby("month_dt")["money"].mean().reset_index())
        avg.columns = ["Month", "AvgSpend"]
        x_n = np.arange(len(avg))
        sl2, ic2 = np.polyfit(x_n, avg["AvgSpend"], 1)
        trend2 = sl2 * x_n + ic2
        fig = go.Figure()
        fig.add_bar(x=avg["Month"], y=avg["AvgSpend"], marker_color=GREEN,
                    name=f"Avg spend ({C})")
        fig.add_scatter(x=avg["Month"], y=trend2, mode="lines", showlegend=False,
                        line=dict(color=RED, dash="dash", width=2))
        d2 = "Spending More ▲" if sl2 > 0 else "Spending Less ▼"
        fig.add_annotation(xref="paper", yref="paper", x=0.01, y=0.96,
                           text=f"Trend: {d2}", showarrow=False,
                           font=dict(size=14, color=RED), bgcolor="rgba(255,255,255,0.85)")
        fig.update_layout(**base_layout(), showlegend=False,
                          yaxis_title=f"Avg Monthly Spend per Regular ({C})")
        st.plotly_chart(fig, use_container_width=True)
        st.caption(f"Average total spend per month per regular customer (≥{min_visits} visits). Shows whether regulars are buying more or less over time.")

    st.markdown('</div>', unsafe_allow_html=True)

with col_reg:
    st.markdown('<div class="card"><p class="card-title">Regular vs One-Time Revenue Split</p>', unsafe_allow_html=True)
    n_reg    = len(regular_cards)
    n_one    = len(one_time_cards)
    ones_rev = one_df["money"].sum()

    fig = go.Figure(go.Pie(
        labels=[f"Regular\n({n_reg} customers)", f"One-Time / Rare\n({n_one} customers)"],
        values=[reg_rev, ones_rev],
        hole=0.52,
        marker_colors=[BLUE, ORANGE],
        textfont_size=12,
        hovertemplate="%{label}<br>Revenue: ₴%{value:,.0f}<br>Share: %{percent}<extra></extra>",
    ))
    fig.update_layout(
        height=CHART_H - 10,
        margin=dict(t=4, b=0, l=0, r=0),
        font=dict(size=12),
        legend=dict(orientation="h", y=-0.15, font=dict(size=11)),
        annotations=[dict(
            text=f"<b>{C}{reg_rev:,.0f}</b><br><span style='font-size:11px'>regular revenue</span>",
            x=0.5, y=0.5, font_size=13, showarrow=False, font_color=BLUE,
            align="center"
        )],
        paper_bgcolor="white", plot_bgcolor="white"
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        f"Slices = revenue (₴) from each segment. "
        f"Regular ({n_reg} customers, ≥{min_visits} visits) vs "
        f"one-time/rare ({n_one} customers). Centre shows total regular revenue."
    )
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown("<div style='margin:2px 0'></div>", unsafe_allow_html=True)

# ── Row 3: Management Focus ───────────────────────────────────────────────────
st.markdown('<div class="card"><p class="card-title">Where Should Management Focus First?</p>', unsafe_allow_html=True)
f1,f2,f3 = st.columns(3)

with f1:
    st.metric("Overall Revenue Trend", rev_direction,
              delta="Sustain momentum" if rev_direction=="Growing" else "Investigate cause — check time patterns above",
              delta_color="normal" if rev_direction=="Growing" else "inverse")
    st.caption(f"Top 3 products = {top3_share:.0f}% of all revenue. Keep them stocked at all times.")

with f2:
    st.metric("Regulars' Avg Monthly Spend", reg_trend_lbl,
              delta="Loyalty deepening" if slope_reg > 0 else "Risk of churn — consider promotions or location change",
              delta_color="normal" if slope_reg > 0 else "inverse")
    st.caption(f"Regulars are {reg_pct_cust:.1f}% of customers but drive {reg_rev_pct:.1f}% of revenue.")

with f3:
    st.metric("Revenue from Regulars", f"{C}{reg_rev:,.0f}",
              delta=f"{reg_rev_pct:.1f}% of total — {'strong base' if reg_rev_pct > 40 else 'low loyalty, act now'}",
              delta_color="normal" if reg_rev_pct > 40 else "inverse")
    st.caption("Priority: loyalty cards, bundle discounts, or better machine placement to grow this segment.")

st.markdown('</div>', unsafe_allow_html=True)
