# 公募基金销售渠道特征分析 Dashboard

数据来源：中国证券投资基金业协会（AMAC）《基金销售行业数据》公开接口，覆盖2021Q1–2025H2共16期、前100名机构的公募基金销售保有规模数据。

## 本地运行

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

## 目录说明

- `dashboard.py` — Streamlit 可视化看板主程序
- `data/` — 清洗后的结构化数据（CSV）及抓取原始数据（JSON）
- `scripts/` — 数据抓取（`fetch_data.py`）、清洗（`build_dataset.py`）、指标计算（`analyze.py`）、报告配图生成（`make_report_charts.py`）脚本

## 部署到 Streamlit Community Cloud

1. 将本仓库推送到你自己的 GitHub 账号下
2. 打开 https://share.streamlit.io ，用 GitHub 账号登录
3. 点击 "New app"，选择本仓库、分支 `main`，主文件路径填 `dashboard.py`
4. 点击 Deploy 即可获得公开访问链接
