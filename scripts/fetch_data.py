"""
抓取中基协基金销售机构公募基金保有规模百强榜单数据。
接口: GET /portal/front/infoPublic/PubAssetSaleScale/getPubAssetSaleScaleByQuarter?year=&quarter=

字段口径说明（协会2024年切换过统计口径，脚本据此打标签，不做无缝拼接）：
- 2021Q1~2023Q4（quarter=1~4，按季度）: num_1=股票+混合公募基金保有规模, num_2=非货币市场公募基金保有规模, num_3=空
- 2024H1~2025H2（quarter=5=上半年,6=下半年，按半年度）: num_1=权益基金保有规模, num_2=非货币市场基金保有规模, num_3=股票型指数基金保有规模
"""
import json
import time
import urllib.request
import urllib.parse

BASE_URL = "https://www.amac.org.cn/portal/front/infoPublic/PubAssetSaleScale/getPubAssetSaleScaleByQuarter"
HEADERS = {"User-Agent": "Mozilla/5.0"}

# (year, quarter, period_label, period_type)
PERIODS = []
for y in (2021, 2022, 2023):
    for q in (1, 2, 3, 4):
        PERIODS.append((y, q, f"{y}Q{q}", "quarter"))
for y in (2024, 2025):
    for q, half in ((5, "H1"), (6, "H2")):
        PERIODS.append((y, q, f"{y}{half}", "half"))


def fetch_period(year, quarter, retries=3):
    params = urllib.parse.urlencode({"year": year, "quarter": quarter, "pageSize": 1000})
    url = f"{BASE_URL}?{params}"
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["data"]["data"]["dataList"]
        except Exception as e:
            print(f"  retry {attempt+1}/{retries} for {year}Q{quarter}: {e}")
            time.sleep(2)
    raise RuntimeError(f"failed to fetch {year}/{quarter}")


def main():
    all_records = []
    for year, quarter, label, ptype in PERIODS:
        rows = fetch_period(year, quarter)
        print(f"{label}: {len(rows)} 条")
        for r in rows:
            all_records.append({
                "period": label,
                "period_type": ptype,
                "year": year,
                "quarter_code": quarter,
                "rank": r["rank"],
                "org_name": r["org_name"],
                "num_1": r["num_1"],
                "num_2": r["num_2"],
                "num_3": r["num_3"],
            })
        time.sleep(0.3)

    with open("data/raw_records.json", "w", encoding="utf-8") as f:
        json.dump(all_records, f, ensure_ascii=False, indent=2)
    print(f"\n共抓取 {len(all_records)} 条记录，已保存到 data/raw_records.json")


if __name__ == "__main__":
    main()
