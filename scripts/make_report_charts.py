"""生成用于报告的静态图表 PNG"""
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

PERIOD_ORDER = (
    [f"{y}Q{q}" for y in (2021, 2022, 2023) for q in (1, 2, 3, 4)]
    + [f"{y}{h}" for y in (2024, 2025) for h in ("H1", "H2")]
)
METRIC_LABELS = {
    "non_money_scale": "非货币市场基金保有规模",
    "equity_scale": "权益/股票+混合基金保有规模",
    "index_scale": "股票型指数基金保有规模",
}
CHANNEL_COLORS = {
    "银行": "#2E5EAA",
    "独立基金销售机构": "#E8833A",
    "券商": "#3FA34D",
    "保险公司": "#B03A5B",
}

channel_share = pd.read_csv("data/channel_share_by_period.csv")
channel_share["period"] = pd.Categorical(channel_share["period"], categories=PERIOD_ORDER, ordered=True)
concentration = pd.read_csv("data/concentration.csv")
concentration["period"] = pd.Categorical(concentration["period"], categories=PERIOD_ORDER, ordered=True)
mix = pd.read_csv("data/category_channel_mix.csv")

# 图1：非货币市场基金渠道份额堆叠面积图（16期全程）
sub = channel_share[channel_share.metric == "non_money_scale"].sort_values("period")
fig1 = go.Figure()
for ch in ["银行", "独立基金销售机构", "券商", "保险公司"]:
    d = sub[sub.channel_type == ch]
    fig1.add_trace(go.Scatter(
        x=d["period"], y=d["share_pct"], mode="lines", stackgroup="one",
        name=ch, line=dict(color=CHANNEL_COLORS[ch]),
    ))
fig1.add_annotation(x="2023Q4", y=1.03, yref="paper", showarrow=False,
                     text="2024年起口径由季度改为半年度", font=dict(color="gray", size=11))
fig1.update_layout(title="非货币市场基金保有规模渠道份额变化（2021Q1-2025H2）",
                    yaxis_title="份额 (%)", xaxis_title="期间", template="plotly_white",
                    width=1000, height=550)
fig1.write_image("data/chart1_channel_share_trend.png", scale=2)

# 图2：集中度趋势 CR10/CR20/HHI（非货币市场基金）
sub2 = concentration[concentration.metric == "non_money_scale"].sort_values("period")
fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=sub2["period"], y=sub2["CR10"], name="CR10", mode="lines+markers"))
fig2.add_trace(go.Scatter(x=sub2["period"], y=sub2["CR20"], name="CR20", mode="lines+markers"))
fig2.add_trace(go.Scatter(x=sub2["period"], y=sub2["HHI"], name="HHI（右轴）", mode="lines+markers", yaxis="y2"))
fig2.update_layout(
    title="非货币市场基金保有规模集中度趋势（CR10/CR20/HHI）",
    xaxis_title="期间", yaxis_title="CR (%)",
    yaxis2=dict(title="HHI", overlaying="y", side="right"),
    template="plotly_white", width=1000, height=550,
)
fig2.write_image("data/chart2_concentration_trend.png", scale=2)

# 图3：2025H2三品类渠道结构对比（分组柱状图）
sub3 = mix[mix.period == "2025H2"].copy()
sub3["metric_label"] = sub3["metric"].map(METRIC_LABELS)
fig3 = px.bar(sub3, x="metric_label", y="share_pct", color="channel_type",
              barmode="group", color_discrete_map=CHANNEL_COLORS,
              title="2025H2 三类基金渠道结构对比",
              labels={"metric_label": "基金品类", "share_pct": "渠道份额 (%)", "channel_type": "渠道类型"})
fig3.update_layout(template="plotly_white", width=1000, height=550)
fig3.write_image("data/chart3_category_channel_mix.png", scale=2)

print("图表已生成：data/chart1_channel_share_trend.png, chart2_concentration_trend.png, chart3_category_channel_mix.png")
