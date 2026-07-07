"""
清洗抓取的原始数据：
1. 按2024年口径切换打上标准化类别标签（equity_scale / non_money_scale / index_scale）
2. 打渠道类型标签（银行/券商/保险公司/独立基金销售机构）
3. 输出长表 data/clean_long.csv
"""
import json
import csv

SPECIAL_CHANNEL = {
    "中国国际金融股份有限公司": "券商",       # 中金公司，无"证券"字样但为券商
    "玄元保险代理有限公司": "独立基金销售机构",  # 保险代理牌照的第三方独立销售机构，非保险公司本身
}


def classify_channel(name: str) -> str:
    if name in SPECIAL_CHANNEL:
        return SPECIAL_CHANNEL[name]
    if "银行" in name:
        return "银行"
    if "保险" in name:
        return "保险公司"
    if "证券" in name:
        return "券商"
    return "独立基金销售机构"


def main():
    records = json.load(open("data/raw_records.json", encoding="utf-8"))

    rows = []
    for r in records:
        year = r["year"]
        is_new_regime = year >= 2024  # 2024年起口径切换
        equity_label = "权益基金" if is_new_regime else "股票+混合基金"
        rows.append({
            "period": r["period"],
            "period_type": r["period_type"],
            "year": year,
            "rank": r["rank"],
            "org_name": r["org_name"],
            "channel_type": classify_channel(r["org_name"]),
            "equity_scale": r["num_1"],
            "equity_label": equity_label,
            "non_money_scale": r["num_2"],
            "index_scale": r["num_3"],  # None for 2021-2023
        })

    fieldnames = ["period", "period_type", "year", "rank", "org_name", "channel_type",
                  "equity_scale", "equity_label", "non_money_scale", "index_scale"]
    with open("data/clean_long.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    print(f"共 {len(rows)} 条记录已写入 data/clean_long.csv")

    # 渠道分类校验：打印每个渠道类型下的机构名，方便人工核对
    from collections import defaultdict
    orgs_by_channel = defaultdict(set)
    for r in rows:
        orgs_by_channel[r["channel_type"]].add(r["org_name"])
    for ch, orgs in orgs_by_channel.items():
        print(f"\n[{ch}] {len(orgs)}家:")
        for o in sorted(orgs):
            print("  ", o)


if __name__ == "__main__":
    main()
