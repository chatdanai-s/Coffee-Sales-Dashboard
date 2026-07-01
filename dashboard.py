import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Coffee Machine Dashboard (Mar 2024 - Mar 2025)", layout="wide", initial_sidebar_state="collapsed")

# === Color Palette ===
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

# === CSS INJECTION - LIGHT/DARK MODE COMPATIBLE ===
# ===== EDIT COLORS HERE =====
LIGHT_BG = "#f0f4f8"
LIGHT_CARD_BG = "#ffffff"
LIGHT_TEXT_PRIMARY = "#0f172a"
LIGHT_TEXT_SECONDARY = "#555555"

DARK_BG = "#1a1a1a"
DARK_CARD_BG = "#2d2d2d"
DARK_TEXT_PRIMARY = "#e8eaed"
DARK_TEXT_SECONDARY = "#b0b0b0"
# ===== END EDITABLE COLORS =====

st.markdown(f"""
<style>
/* ========== LIGHT MODE (DEFAULT) ========== */
.stApp {{
    background: {LIGHT_BG};
}}
[data-testid="stAppViewContainer"] .block-container {{
    padding: 3.2rem 1.2rem 0.4rem !important;
}}

/* ---------- TITLE (LARGE & NOTICEABLE) ---------- */
.dash-title {{
    font-size: 2rem !important;
    font-weight: 900;
    color: {LIGHT_TEXT_PRIMARY};
    line-height: 1.0;
    margin: 0;
    letter-spacing: -0.02em;
}}

/* ---------- CARDS ---------- */
.card {{
    background: {LIGHT_CARD_BG};
    border-radius: 10px;
    padding: 2px 12px 2px;
    margin-bottom: 6px;
    height: 100%;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
}}

.card-title {{
    font-size: 1.25rem !important;
    font-weight: 500;
    color: {LIGHT_TEXT_PRIMARY};
    margin: 0 0 0px;
}}

/* ---------- METRICS ---------- */
div[data-testid="stMetric"] {{
    background: {LIGHT_CARD_BG};
    border-radius: 8px;
    padding: 10px 12px;
}}

div[data-testid="stMetricLabel"] p {{
    font-size: 1.0rem !important;
    color: {LIGHT_TEXT_SECONDARY} !important;
    line-height: 1.3;
    white-space: normal;
    margin-bottom: 4px !important;
}}

div[data-testid="stMetricValue"] {{
    font-size: 3.0rem !important;
    font-weight: 700 !important;
    line-height: 1;
    color: {LIGHT_TEXT_PRIMARY};
}}

div[data-testid="stMetricDelta"] {{
    font-size: 0.8rem !important;
}}

div[data-testid="stMetricDelta"] svg {{
    display: none;
}}

/* ---------- CAPTION ---------- */
div[data-testid="stCaptionContainer"] p {{
    font-size: 0.9rem !important;
    color: {LIGHT_TEXT_SECONDARY};
    margin-top: 2px;
}}

/* ---------- SLIDER ---------- */
div[data-testid="stSlider"] {{
    margin: 2px 0 4px;
}}

div[data-testid="stSlider"] label p {{
    font-size: 0.9rem;
}}

/* ---------- RADIO ---------- */
/* Remove spacing around the whole radio widget */
div[data-testid="stRadio"] {{
    margin: -0.2rem 0 0 1rem !important;
    padding: 0 0 0 0 !important;
}}

/* Remove spacing between radio options */
div[data-baseweb="radio"] {{
    gap: 0 !important;
}}

/* Remove spacing inside each option */
div[data-baseweb="radio"] label,
div[data-baseweb="radio"] p {{
    margin: 0 !important;
    padding: 0 !important;
}}

div[data-testid="stMarkdownContainer"] p {{
    margin: 0 !important;
}}

/* ---------- SELECTBOX ---------- */
div[data-baseweb="select"] {{
    margin: -1.5rem 0 0 0 !important;
}}

div[data-baseweb="select"] > div {{
    border: 1px solid #cbd5e1 !important;
    border-radius: 6px;
}}

div[data-baseweb="select"] * {{
    font-size: 1rem !important;
}}

/* ---------- COLUMNS ---------- */
div[data-testid="column"] {{
    padding-left: 4px;
    padding-right: 4px;
}}

/* ---------- PLOTLY ---------- */
div[data-testid="stPlotlyChart"] {{
    margin: 0 0 0 0 !important;
    padding: 0;
}}

/* ---------- BASE FONT ---------- */
html {{
    font-size: 16px;
}}

/* ========== DARK MODE (MEDIA QUERY) ========== */
@media (prefers-color-scheme: light) {{
    .stApp {{
        background: {DARK_BG};
    }}
    .dash-title {{
        color: {DARK_TEXT_PRIMARY};
    }}
    .card {{
        background: {DARK_CARD_BG};
        box-shadow: 0 1px 3px rgba(255, 255, 255, 0.08);
    }}
    .card-title {{
        color: {DARK_TEXT_PRIMARY};
    }}
    div[data-testid="stMetric"] {{
        background: {DARK_CARD_BG};
    }}
    div[data-testid="stMetricLabel"] p {{
        color: {DARK_TEXT_SECONDARY} !important;
    }}
    div[data-testid="stMetricValue"] {{
        color: {DARK_TEXT_PRIMARY};
    }}
    div[data-testid="stCaptionContainer"] p {{
        color: {DARK_TEXT_SECONDARY};
    }}
}}
</style>
""", unsafe_allow_html=True)

# === Load data and prep ===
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

# === Title and slider ===
title_col, filter_col = st.columns([4, 2.2], vertical_alignment="center")
with title_col:
    st.markdown(
        '<p class="dash-title">Coffee Machine Dashboard</p>',
        unsafe_allow_html=True,
    )
with filter_col:
    left, right = st.columns([1, 3], vertical_alignment="center")
    with left:
        st.markdown("""
        <div style="
            text-align:right;
            margin-top:-18px;
            font-size:1.0rem;
            font-weight:600;
            white-space:nowrap;
        ">
            Filter regular visits ≥
        </div>
        """, unsafe_allow_html=True)
    with right:
        min_visits = st.slider(
            "",
            2, 20, 5,
            label_visibility="collapsed",
        )

# === Customer segmentation ===
cv_all = df.groupby("card")["money"].agg(["count","sum"]).reset_index()
cv_all.columns = ["card","visits","revenue"]
regular_cards  = set(cv_all[cv_all["visits"] >= min_visits]["card"])
one_time_cards = set(cv_all[cv_all["visits"] <  min_visits]["card"])
df["customer_type"] = np.where(df["card"].isin(regular_cards), "Regular", "One-Time / Rare")
reg_df = df[df["customer_type"] == "Regular"]
one_df = df[df["customer_type"] == "One-Time / Rare"]

# === KPI computations ===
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

# === KPI banner ===
k1,k2,k3,k4,k5,k6 = st.columns(6)
k1.metric("Total Revenue",    f"{C}{total_rev:,.0f}")
k2.metric("Total Orders",     f"{total_orders:,}")
k3.metric("Avg Order Value",  f"{C}{aov:.2f}")
k4.metric("Top Product",      top_product)
with k5:
    st.metric(f"Regular Customers (≥{min_visits} visits)", f"{reg_pct_cust:.1f}%")
    st.markdown(
        "<div style='background:#fff;border-radius:8px;padding:4px 12px;margin-top:-40px;'><p style='font-size:1rem;color:#555;margin:0;'>of customers</p></div>",
        unsafe_allow_html=True,
    )
with k6:
    st.metric("Regulars' Revenue Share", f"{reg_rev_pct:.1f}%")
    st.markdown(
        "<div style='background:#fff;border-radius:8px;padding:4px 12px;margin-top:-40px;'><p style='font-size:1rem;color:#555;margin:0;'>of total revenue</p></div>",
        unsafe_allow_html=True,
    )

# === Row 1: Revenue & Growth | Time Patterns ===
col_rev, col_time = st.columns([3, 2])

with col_rev:
    st.markdown('<div class="card"><p class="card-title">Revenue & Growth</p>', unsafe_allow_html=True)
    rv1, rv2, rv3 = st.columns(3)
    rv1.markdown(
        "<div style='margin-left:1rem;'><b>Granularity</b></div>",
        unsafe_allow_html=True,
    )
    gran = rv1.radio("", ["Weekly","Monthly"], horizontal=True, label_visibility="collapsed", key="gran")
    rv2.markdown(
        "<div style='margin-left:1rem;'><b>Metric</b></div>",
        unsafe_allow_html=True,
    )
    metric = rv2.radio("", [f"Revenue ({C})","Orders"], horizontal=True, label_visibility="collapsed", key="rmetric")
    coffee_options = ["All Coffee Types"] + sorted(df["coffee_name"].unique().tolist())
    rv3.markdown("**Coffee type**")
    selected_coffee = rv3.selectbox("", coffee_options, key="coffee_filter")
    
    df_filtered = df if selected_coffee == "All Coffee Types" else df[df["coffee_name"] == selected_coffee]
    period_col = "week" if gran == "Weekly" else "month_dt"
    rev_ts = df_filtered.groupby(period_col).agg(Revenue=("money","sum"), Orders=("money","count")).reset_index()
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
    st.markdown(
        "<div style='margin-left:1rem;'><b>View by</b></div>",
        unsafe_allow_html=True,
    )
    pattern = st.radio(
        "",
        ["Hourly", "Weekday", "Quarter"],
        horizontal=True,
        label_visibility="collapsed",
        key="tpat",
    )
    if pattern == "Hourly":
        g = df.groupby("hour")["money"].sum().reindex(range(24), fill_value=0).reset_index()
        g.columns = ["Hour of Day", f"Revenue ({C})"]
        g["Hour of Day"] = g["Hour of Day"].astype(int)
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

# === Row 2: Products | Customer Intelligence | Regular Breakdown ===
col_prod, col_cust, col_reg = st.columns([2, 3, 2])

with col_prod:
    st.markdown('<div class="card"><p class="card-title">Product Performance</p>', unsafe_allow_html=True)
    pview = st.radio(
        "",
        ["Revenue Rank", "Monthly Fads"],
        horizontal=True,
        label_visibility="collapsed",
        key="pview",
    )
    if pview == "Revenue Rank":
        g = df.groupby("coffee_name")["money"].sum().sort_values(ascending=True).reset_index()
        g.columns = ["Product", f"Revenue ({C})"]
        colors = PRODUCT_COLORS[:len(g)][::-1]
        fig = go.Figure(go.Bar(
            x=g[f"Revenue ({C})"], y=g["Product"], orientation="h",
            marker_color=colors,
            text=g[f"Revenue ({C})"].apply(lambda x: f"{C}{x:,.0f}"),
            textposition="outside"
        ))
        fig.update_layout(**base_layout(), xaxis_range=[0, 1.15 * g[f"Revenue ({C})"].max()], yaxis_title=None, xaxis_title=f"Revenue ({C})")
        st.plotly_chart(fig, use_container_width=True)
    else:
        g = df.groupby(["month_dt","coffee_name"])["money"].sum().reset_index()
        g["Share (%)"] = g.groupby("month_dt")["money"].transform(lambda x: x / x.sum() * 100)
        pivot = g.pivot(index="coffee_name", columns="month_dt", values="Share (%)").fillna(0)
        pivot.columns = [c.strftime("%b %Y") for c in pivot.columns]
        custom_color_scale = [[0, "#ee3e32"], [0.50, "#E0E0E0"], [1, "#7d8ec4"]]
        fig = px.imshow(pivot, color_continuous_scale=custom_color_scale, aspect="auto",
                        labels={"color":"Rev Share (%)"})
        fig.update_layout(**base_layout(), xaxis_tickangle=-45, coloraxis_showscale=False)
        fig.update_xaxes(title=None); fig.update_yaxes(title=None)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Red = low share, White = medium share, Blue = dominant product that month.")
    st.markdown('</div>', unsafe_allow_html=True)

with col_cust:
    st.markdown('<div class="card"><p class="card-title">Customer Intelligence</p>', unsafe_allow_html=True)
    cview = st.radio(
        "",
        ["Top Customers by Revenue", "Revenue: Regular vs One-Time", f"Avg Monthly Spend per Regular"],
        horizontal=True,
        label_visibility="collapsed",
        key="cview",
    )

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
        f"Slices = revenue (₴) from each segment.<br>"
        f"Regular ({n_reg} customers, ≥{min_visits} visits) vs one-time/rare ({n_one} customers).<br>",
        unsafe_allow_html=True,
    )
    st.markdown('</div>', unsafe_allow_html=True)

# === Row 3: Management Focus ===
st.markdown(
'<div class="card"><p class="card-title" style="text-align:center;">Where Should Management Focus First?</p>',
    unsafe_allow_html=True,
)
f1,f2,f3 = st.columns(3)

with f1:
    st.metric("Overall Revenue Trend", rev_direction,
              delta="Sustain momentum" if rev_direction=="Growing" else "Investigate cause: check time patterns above",
              delta_color="normal" if rev_direction=="Growing" else "inverse")
    st.caption(f"Top 3 products = {top3_share:.0f}% of all revenue. Keep them stocked at all times.")

with f2:
    st.metric("Regulars' Avg Monthly Spend", reg_trend_lbl,
              delta="Loyalty deepening" if slope_reg > 0 else "Risk of churn: consider promotions or location change",
              delta_color="normal" if slope_reg > 0 else "inverse")
    st.caption(f"Regulars are {reg_pct_cust:.1f}% of customers but drive {reg_rev_pct:.1f}% of revenue.")

with f3:
    st.metric("Revenue from Regulars", f"{C}{reg_rev:,.0f}",
              delta=f"{reg_rev_pct:.1f}% of total: {'strong base' if reg_rev_pct > 40 else 'low loyalty, act now'}",
              delta_color="normal" if reg_rev_pct > 40 else "inverse")
    st.caption("Priority: loyalty cards, bundle discounts, or better machine placement to grow this segment.")

st.markdown('</div>', unsafe_allow_html=True)