"""
基于 data/clean_long.csv 计算分析指标，产出供报告与Dashboard使用的中间结果。
"""
import pandas as pd
import numpy as np

PERIOD_ORDER = (
    [f"{y}Q{q}" for y in (2021, 2022, 2023) for q in (1, 2, 3, 4)]
    + [f"{y}{h}" for y in (2024, 2025) for h in ("H1", "H2")]
)

df = pd.read_csv("data/clean_long.csv")
df["period"] = pd.Categorical(df["period"], categories=PERIOD_ORDER, ordered=True)

METRICS = {
    "non_money_scale": "非货币市场基金保有规模",   # 贯穿16期
    "equity_scale": "权益/股票+混合基金保有规模",  # 贯穿16期，2024年起口径切换
    "index_scale": "股票型指数基金保有规模",       # 仅2024H1起4期
}

# ---------- 1. 渠道份额 by period x metric ----------
channel_share_rows = []
for metric in METRICS:
    sub = df.dropna(subset=[metric]).copy()
    for period, g in sub.groupby("period", observed=True):
        total = g[metric].sum()
        if total <= 0:
            continue
        by_channel = g.groupby("channel_type")[metric].sum()
        for channel, val in by_channel.items():
            channel_share_rows.append({
                "period": period,
                "metric": metric,
                "channel_type": channel,
                "scale_sum": val,
                "total_scale": total,
                "share_pct": round(val / total * 100, 2),
            })
channel_share = pd.DataFrame(channel_share_rows)
channel_share["period"] = pd.Categorical(channel_share["period"], categories=PERIOD_ORDER, ordered=True)
channel_share = channel_share.sort_values(["metric", "period", "channel_type"])
channel_share.to_csv("data/channel_share_by_period.csv", index=False, encoding="utf-8-sig")

# ---------- 2. 集中度 CR10 / CR20 / HHI ----------
conc_rows = []
for metric in METRICS:
    sub = df.dropna(subset=[metric]).copy()
    for period, g in sub.groupby("period", observed=True):
        total = g[metric].sum()
        if total <= 0:
            continue
        g_sorted = g.sort_values(metric, ascending=False)
        shares = g_sorted[metric] / total
        cr10 = shares.iloc[:10].sum() * 100
        cr20 = shares.iloc[:20].sum() * 100
        hhi = (shares * 100) .pow(2).sum()  # HHI以百分比份额平方和计
        conc_rows.append({
            "period": period, "metric": metric,
            "CR10": round(cr10, 2), "CR20": round(cr20, 2), "HHI": round(hhi, 1),
        })
concentration = pd.DataFrame(conc_rows)
concentration["period"] = pd.Categorical(concentration["period"], categories=PERIOD_ORDER, ordered=True)
concentration = concentration.sort_values(["metric", "period"])
concentration.to_csv("data/concentration.csv", index=False, encoding="utf-8-sig")

# ---------- 3. 2024年后三品类渠道结构对比（同一期内三品类横向对比）----------
mix_rows = []
new_regime_periods = ["2024H1", "2024H2", "2025H1", "2025H2"]
sub = df[df["period"].isin(new_regime_periods)]
for metric in METRICS:
    m = sub.dropna(subset=[metric])
    for period, g in m.groupby("period", observed=True):
        total = g[metric].sum()
        if total <= 0:
            continue
        by_channel = g.groupby("channel_type")[metric].sum()
        for channel, val in by_channel.items():
            mix_rows.append({
                "period": period, "metric": metric, "channel_type": channel,
                "share_pct": round(val / total * 100, 2),
            })
category_channel_mix = pd.DataFrame(mix_rows)
category_channel_mix.to_csv("data/category_channel_mix.csv", index=False, encoding="utf-8-sig")

# ---------- 4. 机构份额升降榜（以非货币市场基金保有规模，首末两期对比：2021Q1 vs 2025H2）----------
first_period, last_period = "2021Q1", "2025H2"
metric = "non_money_scale"
first_df = df[df["period"] == first_period].dropna(subset=[metric])
last_df = df[df["period"] == last_period].dropna(subset=[metric])
first_total = first_df[metric].sum()
last_total = last_df[metric].sum()
first_share = (first_df.set_index("org_name")[metric] / first_total * 100).rename("first_share_pct")
last_share = (last_df.set_index("org_name")[metric] / last_total * 100).rename("last_share_pct")
channel_map = df.drop_duplicates("org_name").set_index("org_name")["channel_type"]

movers = pd.concat([first_share, last_share], axis=1)
movers["channel_type"] = movers.index.map(channel_map)
movers["first_share_pct"] = movers["first_share_pct"].fillna(0)
movers["last_share_pct"] = movers["last_share_pct"].fillna(0)
movers["share_change_pct_pt"] = round(movers["last_share_pct"] - movers["first_share_pct"], 3)
movers = movers.sort_values("share_change_pct_pt", ascending=False)
movers.to_csv("data/org_movers.csv", encoding="utf-8-sig")

print("=== 渠道份额（最新一期 2025H2，非货币市场基金）===")
print(channel_share[(channel_share.period == "2025H2") & (channel_share.metric == "non_money_scale")]
      [["channel_type", "share_pct"]].sort_values("share_pct", ascending=False).to_string(index=False))

print("\n=== 渠道份额（首期 2021Q1，非货币市场基金）===")
print(channel_share[(channel_share.period == "2021Q1") & (channel_share.metric == "non_money_scale")]
      [["channel_type", "share_pct"]].sort_values("share_pct", ascending=False).to_string(index=False))

print("\n=== 集中度趋势（非货币市场基金，首末期对比）===")
print(concentration[(concentration.metric == "non_money_scale") & (concentration.period.isin([first_period, last_period]))].to_string(index=False))

print("\n=== 三品类渠道结构对比（2025H2）===")
print(category_channel_mix[category_channel_mix.period == "2025H2"].pivot(index="channel_type", columns="metric", values="share_pct").to_string())

print("\n=== 份额提升TOP10（2021Q1 -> 2025H2，非货币市场基金）===")
print(movers.head(10)[["channel_type", "first_share_pct", "last_share_pct", "share_change_pct_pt"]].to_string())

print("\n=== 份额下滑TOP10 ===")
print(movers.tail(10)[["channel_type", "first_share_pct", "last_share_pct", "share_change_pct_pt"]].to_string())

print("\n中间结果已保存：channel_share_by_period.csv / concentration.csv / category_channel_mix.csv / org_movers.csv")
