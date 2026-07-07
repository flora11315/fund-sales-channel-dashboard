import pandas as pd
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

DARK = RGBColor(0x1F, 0x2A, 0x44)
ACCENT = RGBColor(0x2E, 0x5E, 0xAA)

doc = Document()

# 全局字体（中文用宋体，避免中文渲染为方块）
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")


def set_cjk(run, font="SimSun"):
    run.font.name = font
    run.element.rPr.rFonts.set(qn("w:eastAsia"), font)


def add_title(text, size=22, color=DARK, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6):
    p = doc.add_paragraph()
    p.alignment = align
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    set_cjk(r)
    p.paragraph_format.space_after = Pt(space_after)
    return p


def add_heading(text, level=1):
    h = doc.add_heading(level=level)
    r = h.add_run(text)
    r.font.color.rgb = ACCENT
    set_cjk(r)
    return h


def add_para(text, size=11, bold=False, italic=False, color=None, space_after=8):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    if color:
        r.font.color.rgb = color
    set_cjk(r)
    p.paragraph_format.space_after = Pt(space_after)
    return p


def add_bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    r = p.add_run(text)
    r.font.size = Pt(10.5)
    set_cjk(r)
    return p


def add_image(path, width=6.3):
    doc.add_picture(path, width=Inches(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        r = hdr[i].paragraphs[0].add_run(h)
        r.font.bold = True
        r.font.size = Pt(10)
        set_cjk(r)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            r = cells[i].paragraphs[0].add_run(str(val))
            r.font.size = Pt(10)
            set_cjk(r)
    return table


# ============ 封面 ============
add_title("公募基金销售机构渠道特征分析报告", size=24)
add_title("——基于中基协基金销售保有规模百强榜单（2021Q1–2025H2）", size=13, bold=False, color=RGBColor(0x66, 0x66, 0x66), space_after=20)
add_para("数据来源：中国证券投资基金业协会（AMAC）《基金销售行业数据》公开接口，https://www.amac.org.cn/sjtj/datastatistics/fundsalesindustrydata/",
         size=9.5, color=RGBColor(0x88, 0x88, 0x88), space_after=2)
add_para("报告生成日期：2026年7月7日", size=9.5, color=RGBColor(0x88, 0x88, 0x88), space_after=24)

# ============ 数据说明 ============
add_heading("一、数据说明", level=1)
add_para("样本范围：2021Q1–2023Q4 共12个季度（按季度披露），2024H1–2025H2 共4个半年度（协会自2024年起将披露频率由季度调整为半年度），合计16期、1,600条机构-期间记录，覆盖每期披露的前100家机构。")
add_para("口径切换提示：2024年起协会同步调整了榜单口径——2021–2023年披露的是“股票+混合公募基金保有规模”“非货币市场公募基金保有规模”两项；2024年起改为“权益基金保有规模”“非货币市场基金保有规模”“股票型指数基金保有规模”三项（新增指数基金单列，权益基金口径略宽于此前的股票+混合）。本报告以贯穿全程、口径基本一致的“非货币市场基金保有规模”作为长趋势主线；“权益基金/股票+混合基金”做近似趋势衔接并标注切换点；“股票型指数基金”仅对2024H1起4期做横向结构分析。")
add_para("渠道分类方法：协会原始数据不含渠道类型标签，本报告按机构名称规则将135家机构归入四类渠道——银行（35家）、券商（70家）、独立基金销售机构（29家）、保险公司（1家）。个别机构因行业并购重组更名（如国泰君安与海通证券于2025年合并为“国泰海通证券”、国联证券与民生证券合并为“国联民生证券”），在机构层面的历史对比中会呈现非有机的份额跳变，报告在相关结论中已作说明，但不影响渠道类型层面的加总分析。")

doc.add_page_break()

# ============ 核心结论 ============
add_heading("二、核心结论", level=1)

# 结论1
add_heading("结论一：银行渠道主导地位持续消退，独立基金销售机构与券商双线承接", level=2)
add_para("以覆盖全程的“非货币市场基金保有规模”衡量，银行渠道份额从2021Q1的57.88%降至2025H2的41.66%，5年间流失16.22个百分点，是唯一份额趋势性下滑的渠道类型；同期独立基金销售机构份额从27.11%升至34.39%（+7.28pct），券商从14.81%升至22.16%（+7.35pct），二者几乎等量承接了银行流失的份额，保险公司份额虽从0.19%升至1.79%，但基数极小、且主要由中国人寿保险一家贡献。")
add_image("data/chart1_channel_share_trend.png")
add_para("机构层面，份额下滑最明显的集中在国有大型银行：工商银行（-3.92pct）、中国银行（-3.27pct）、建设银行（-2.89pct）、农业银行（-2.14pct）、交通银行（-1.99pct）；份额提升最快的则以互联网系独立销售平台为主：蚂蚁基金（+1.81pct）、腾安基金（+1.77pct）、基煜基金（+1.68pct），叠加中国人寿保险（+1.59pct，低基数下的高增速）。这说明客户购买公募基金的入口正从银行网点/私行体系向线上独立平台和券商账户迁移。", space_after=12)

# 结论2
add_heading("结论二：行业集中度持续走低，头部机构的绝对控制力减弱", level=2)
add_para("非货币市场基金保有规模的集中度指标全线下降：CR10从65.34%降至56.27%（-9.07pct），CR20从81.09%降至74.45%（-6.64pct），HHI从582.5降至527.1。三项指标同步下行，说明前十/前二十大机构对市场份额的掌控力在减弱，腰部及新兴机构对头部份额形成持续蚕食。")
add_image("data/chart2_concentration_trend.png")
add_para("结合结论一看，集中度下降的本质是国有大行（原本的头部集中来源）份额被独立销售机构和券商分流的结果——渠道格局从“银行寡头”向“银行、独立基金销售机构、券商三足鼎立”演化，行业竞争烈度在渠道端趋于上升。", space_after=12)

# 结论3
add_heading("结论三：不同基金品类的渠道依赖结构分化明显，指数基金高度依赖券商渠道", level=2)
add_para("以2025H2横截面对比三类基金的渠道结构：权益基金和非货币市场基金仍是银行渠道领先（份额分别为40.20%、41.66%），渠道结构相对接近；但股票型指数基金的渠道结构完全反转——券商渠道份额高达54.45%，是银行渠道（14.82%）的3.7倍，也明显高于独立基金销售机构（30.31%）。")
add_image("data/chart3_category_channel_mix.png")
add_para("这一分化源于底层交易机制的差异：股票型指数基金（尤其ETF及其联接产品）高度依赖券商的场内交易账户体系、做市支持与投顾工具，而主动权益类和非货币类基金更依赖银行私行/零售客户的长期理财配置习惯与柜台代销网络。对基金销售渠道策略的启示是：布局指数化/ETF业务应优先绑定券商渠道资源（如做市商合作、投顾联动、场内交易便利性），简单复用权益类产品的银行代销打法难以奏效。", space_after=12)

doc.add_page_break()

# ============ 附录：关键数据表 ============
add_heading("三、附录：关键数据表", level=1)

add_heading("2025H2 三类基金渠道份额（%）", level=2)
add_table(
    ["渠道类型", "权益基金", "非货币市场基金", "股票型指数基金"],
    [
        ["银行", "40.20", "41.66", "14.82"],
        ["独立基金销售机构", "30.02", "34.39", "30.31"],
        ["券商", "27.17", "22.16", "54.45"],
        ["保险公司", "2.60", "1.79", "0.43"],
    ],
)

doc.add_paragraph()
add_heading("非货币市场基金份额变化 TOP10（2021Q1 → 2025H2）", level=2)
movers = pd.read_csv("data/org_movers.csv")
top10 = movers.sort_values("share_change_pct_pt", ascending=False).head(10)
bot10 = movers.sort_values("share_change_pct_pt", ascending=True).head(10)

add_para("份额提升 TOP10：", bold=True, space_after=4)
add_table(
    ["机构名称", "渠道类型", "2021Q1份额(%)", "2025H2份额(%)", "变动(pct)"],
    [[r.org_name, r.channel_type, f"{r.first_share_pct:.2f}", f"{r.last_share_pct:.2f}", f"+{r.share_change_pct_pt:.2f}"]
     for r in top10.itertuples()],
)

doc.add_paragraph()
add_para("份额下滑 TOP10：", bold=True, space_after=4)
add_table(
    ["机构名称", "渠道类型", "2021Q1份额(%)", "2025H2份额(%)", "变动(pct)"],
    [[r.org_name, r.channel_type, f"{r.first_share_pct:.2f}", f"{r.last_share_pct:.2f}", f"{r.share_change_pct_pt:.2f}"]
     for r in bot10.itertuples()],
)

doc.add_paragraph()
add_para("注：国泰海通证券股份有限公司的份额跳变（+1.75pct）主要来自2025年国泰君安证券与海通证券的合并重组，属于并购导致的口径合并，非纯粹的有机市场份额增长，解读时需与其他机构区分对待。",
         size=9, italic=True, color=RGBColor(0x88, 0x88, 0x88))

doc.save("公募基金销售渠道特征分析报告.docx")
print("报告已生成：公募基金销售渠道特征分析报告.docx")
