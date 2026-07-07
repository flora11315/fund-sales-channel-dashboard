import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="公募基金销售渠道特征分析", layout="wide")

PERIOD_ORDER = (
    [f"{y}Q{q}" for y in (2021, 2022, 2023) for q in (1, 2, 3, 4)]
    + [f"{y}{h}" for y in (2024, 2025) for h in ("H1", "H2")]
)
METRIC_LABELS = {
    "non_money_scale": "非货币市场基金保有规模（贯穿16期）",
    "equity_scale": "权益/股票+混合基金保有规模（2024年起口径切换）",
    "index_scale": "股票型指数基金保有规模（仅2024H1起4期）",
}
CHANNEL_COLORS = {
    "银行": "#2E5EAA",
    "独立基金销售机构": "#E8833A",
    "券商": "#3FA34D",
    "保险公司": "#B03A5B",
}


@st.cache_data
def load_data():
    long_df = pd.read_csv("data/clean_long.csv")
    long_df["period"] = pd.Categorical(long_df["period"], categories=PERIOD_ORDER, ordered=True)
    channel_share = pd.read_csv("data/channel_share_by_period.csv")
    channel_share["period"] = pd.Categorical(channel_share["period"], categories=PERIOD_ORDER, ordered=True)
    concentration = pd.read_csv("data/concentration.csv")
    concentration["period"] = pd.Categorical(concentration["period"], categories=PERIOD_ORDER, ordered=True)
    mix = pd.read_csv("data/category_channel_mix.csv")
    movers = pd.read_csv("data/org_movers.csv")
    return long_df, channel_share, concentration, mix, movers


long_df, channel_share, concentration, mix, movers = load_data()

st.title("公募基金销售机构渠道特征分析 Dashboard")
st.caption("数据来源：中基协《基金销售行业数据》公开接口 · 覆盖 2021Q1–2025H2 共16期、前100名机构")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["核心结论概览", "渠道份额趋势", "集中度分析", "品类渠道结构对比", "机构数据钻取"])

# ---------------- Tab1: 概览 ----------------
with tab1:
    col1, col2, col3 = st.columns(3)
    non_money = channel_share[channel_share.metric == "non_money_scale"]
    first_bank = non_money[(non_money.period == "2021Q1") & (non_money.channel_type == "银行")]["share_pct"].iloc[0]
    last_bank = non_money[(non_money.period == "2025H2") & (non_money.channel_type == "银行")]["share_pct"].iloc[0]
    conc_nm = concentration[concentration.metric == "non_money_scale"]
    cr10_first = conc_nm[conc_nm.period == "2021Q1"]["CR10"].iloc[0]
    cr10_last = conc_nm[conc_nm.period == "2025H2"]["CR10"].iloc[0]
    idx_broker = mix[(mix.period == "2025H2") & (mix.metric == "index_scale") & (mix.channel_type == "券商")]["share_pct"].iloc[0]

    col1.metric("银行渠道份额（非货币基金）", f"{last_bank:.1f}%", f"{last_bank - first_bank:+.1f}pct vs 2021Q1")
    col2.metric("CR10 集中度（非货币基金）", f"{cr10_last:.1f}%", f"{cr10_last - cr10_first:+.1f}pct vs 2021Q1")
    col3.metric("指数基金券商渠道份额（2025H2）", f"{idx_broker:.1f}%", "远超银行渠道14.8%")

    st.markdown("""
### 三条核心结论
**1. 银行渠道主导地位持续消退，独立基金销售机构与券商双线承接**
非货币市场基金保有规模中，银行份额从2021Q1的57.88%降至2025H2的41.66%（-16.22pct），独立基金销售机构（+7.28pct）与券商（+7.35pct）几乎等量承接。国有大行（工商、中国、建设、农业银行）份额下滑最明显，蚂蚁基金、腾安基金等互联网独立平台增长最快。

**2. 行业集中度持续走低，头部机构垄断力减弱**
CR10从65.34%降至56.27%，CR20从81.09%降至74.45%，HHI从582.5降至527.1，三项指标同步下行，反映腰部及新兴机构对头部份额的持续蚕食。

**3. 不同基金品类渠道依赖结构分化明显，指数基金高度依赖券商渠道**
2025H2数据显示，权益/非货币基金仍是银行渠道领先（40-42%），但股票型指数基金渠道结构完全反转——券商渠道份额高达54.45%，是银行渠道的3.7倍，源于ETF场内交易对券商账户体系的依赖。
""")

# ---------------- Tab2: 渠道份额趋势 ----------------
with tab2:
    metric = st.selectbox("选择基金类别", list(METRIC_LABELS.keys()), format_func=lambda x: METRIC_LABELS[x], key="t2_metric")
    sub = channel_share[channel_share.metric == metric].sort_values("period")
    fig = go.Figure()
    for ch in ["银行", "独立基金销售机构", "券商", "保险公司"]:
        d = sub[sub.channel_type == ch]
        if d.empty:
            continue
        fig.add_trace(go.Scatter(x=d["period"], y=d["share_pct"], mode="lines", stackgroup="one",
                                  name=ch, line=dict(color=CHANNEL_COLORS[ch])))
    fig.update_layout(title=f"{METRIC_LABELS[metric]} — 渠道份额堆叠趋势", yaxis_title="份额 (%)",
                       xaxis_title="期间", template="plotly_white", height=550)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("2024年起披露频率由季度改为半年度，同时榜单口径同步调整，详见报告数据说明。")

# ---------------- Tab3: 集中度分析 ----------------
with tab3:
    metric3 = st.selectbox("选择基金类别", list(METRIC_LABELS.keys()), format_func=lambda x: METRIC_LABELS[x], key="t3_metric")
    sub3 = concentration[concentration.metric == metric3].sort_values("period")
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(x=sub3["period"], y=sub3["CR10"], name="CR10 (%)", mode="lines+markers"))
    fig3.add_trace(go.Scatter(x=sub3["period"], y=sub3["CR20"], name="CR20 (%)", mode="lines+markers"))
    fig3.add_trace(go.Scatter(x=sub3["period"], y=sub3["HHI"], name="HHI（右轴）", mode="lines+markers", yaxis="y2"))
    fig3.update_layout(title=f"{METRIC_LABELS[metric3]} — 集中度趋势", xaxis_title="期间", yaxis_title="CR (%)",
                        yaxis2=dict(title="HHI", overlaying="y", side="right"),
                        template="plotly_white", height=550)
    st.plotly_chart(fig3, use_container_width=True)
    st.dataframe(sub3[["period", "CR10", "CR20", "HHI"]].reset_index(drop=True), use_container_width=True)

# ---------------- Tab4: 品类渠道结构对比 ----------------
with tab4:
    periods_avail = ["2024H1", "2024H2", "2025H1", "2025H2"]
    period4 = st.selectbox("选择期间（仅2024年后三品类均可比）", periods_avail, index=len(periods_avail) - 1)
    sub4 = mix[mix.period == period4].copy()
    sub4["metric_label"] = sub4["metric"].map(METRIC_LABELS)
    fig4 = px.bar(sub4, x="metric_label", y="share_pct", color="channel_type", barmode="group",
                  color_discrete_map=CHANNEL_COLORS, title=f"{period4} 三类基金渠道结构对比",
                  labels={"metric_label": "基金品类", "share_pct": "渠道份额 (%)", "channel_type": "渠道类型"})
    fig4.update_layout(template="plotly_white", height=550)
    st.plotly_chart(fig4, use_container_width=True)

# ---------------- Tab5: 机构数据钻取 ----------------
with tab5:
    col1, col2 = st.columns(2)
    period5 = col1.selectbox("期间", PERIOD_ORDER, index=PERIOD_ORDER.index("2025H2"))
    channel5 = col2.multiselect("渠道类型", ["银行", "券商", "独立基金销售机构", "保险公司"],
                                 default=["银行", "券商", "独立基金销售机构", "保险公司"])
    sub5 = long_df[(long_df.period == period5) & (long_df.channel_type.isin(channel5))].sort_values("rank")
    st.dataframe(
        sub5[["rank", "org_name", "channel_type", "equity_label", "equity_scale", "non_money_scale", "index_scale"]]
        .rename(columns={"rank": "排名", "org_name": "机构名称", "channel_type": "渠道类型",
                          "equity_label": "权益类口径", "equity_scale": "权益/股票+混合(亿元)",
                          "non_money_scale": "非货币市场(亿元)", "index_scale": "股票型指数(亿元)"}),
        use_container_width=True, height=500,
    )

    st.markdown("#### 机构份额变动（2021Q1 → 2025H2，非货币市场基金）")
    top_n = st.slider("显示头尾各N家机构", 5, 20, 10)
    show = pd.concat([movers.head(top_n), movers.tail(top_n)])
    fig5 = px.bar(show, x="share_change_pct_pt", y="org_name", color="channel_type", orientation="h",
                  color_discrete_map=CHANNEL_COLORS, title="份额变动 (百分点)",
                  labels={"share_change_pct_pt": "份额变动 (pct)", "org_name": "机构名称"})
    fig5.update_layout(template="plotly_white", height=max(400, top_n * 35), yaxis=dict(categoryorder="total ascending"))
    st.plotly_chart(fig5, use_container_width=True)
    st.caption("注：国泰海通证券的份额跳变主要来自2025年国泰君安与海通证券合并重组，非有机增长。")
