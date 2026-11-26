"""
l5_visualization.py —— 数据分析第 5 课：Matplotlib + Seaborn（把结论画出来）

分析的最后一步是"让人一眼看懂"。这一课做 6 张图，全部存到 output/ 目录。

两条铁律：
  1. 先把数算好，再画图 —— 画图代码里不要塞计算逻辑
  2. 一张图只讲一件事 —— 图能被一句话概括，才算合格

题目
1. 设置中文字体（不设置就是一堆方块）。
2. 折线图：月度 GMV 趋势。
3. 条形图：各品类 GMV（要排序、要在柱子上标数值）。
4. 水平条形图：GMV 前 10 的商品。
5. 直方图：订单金额分布（看长尾）。
6. 箱线图：各渠道客单价（看中位数和离群点）。
7. 热力图：渠道 × 品类。
8. 拼一张 2×2 的仪表盘，作为项目报告首页图。
"""

import matplotlib
matplotlib.use("Agg")            # 不弹窗，直接存文件；想弹窗就删掉这行并加 plt.show()
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path

# ============================================================ 0. 全局设置
DATA = Path(__file__).resolve().parents[1] / "data"
OUT = Path(__file__).resolve().parents[1] / "output"
OUT.mkdir(exist_ok=True)

# 中文字体：Windows 用微软雅黑；不加这两行，图上的中文全是口口口
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False       # 让负号正常显示
plt.rcParams["figure.dpi"] = 110                 # 屏幕上的清晰度
plt.rcParams["savefig.bbox"] = "tight"           # 存图时自动裁掉白边

# 统一配色，避免每张图颜色乱飞
C_MAIN, C_ACC, C_GRAY = "#2E5E8C", "#E0813A", "#9AA5B1"

# ============================================================ 数据准备
orders = pd.read_csv(DATA / "mall_orders.csv", parse_dates=["order_date"])
products = pd.read_csv(DATA / "mall_products.csv")

orders["discount_rate"] = orders["discount_rate"].fillna(0)
orders["amount"] = (orders["quantity"] * orders["unit_price"] * (1 - orders["discount_rate"])).round(2)
valid = orders[orders["status"] == "已完成"].copy()
merged = valid.merge(products, on="product_id", how="left")
print(f"有效订单 {len(valid)} 单，GMV {valid['amount'].sum():,.0f} 元\n")

# ============================================================ 1. 折线图
monthly = valid.groupby(valid["order_date"].dt.month)["amount"].sum()

fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(monthly.index, monthly.values, marker="o", color=C_MAIN, linewidth=2, markersize=6)

# 给最高点和次高点加注释 —— 好图的关键就在这种小细节
for m in [monthly.idxmax(), monthly.nlargest(2).index[1]]:
    ax.annotate(f"{monthly[m]:,.0f}", xy=(m, monthly[m]),
                xytext=(0, 10), textcoords="offset points",
                ha="center", fontsize=9, color=C_ACC, fontweight="bold")

peak_share = monthly[monthly.nlargest(2).index].sum() / monthly.sum()
peak_months = monthly.nlargest(2).index.tolist()

ax.set_title(f"2024 年月度 GMV：{peak_months[0]} 月与 {peak_months[1]} 月合计占 {peak_share:.0%}",
             fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("月份")
ax.set_ylabel("GMV（元）")
ax.set_xticks(range(1, 13))
ax.grid(True, alpha=0.3, linestyle="--")
ax.spines[["top", "right"]].set_visible(False)       # 去掉上右边框，图更清爽
fig.savefig(OUT / "01_月度GMV趋势.png")
plt.close(fig)
print("已存 01_月度GMV趋势.png")

# ============================================================ 2. 条形图
by_cat = merged.groupby("category")["amount"].sum().sort_values(ascending=True)

fig, ax = plt.subplots(figsize=(8, 4.2))
colors = [C_ACC] * len(by_cat)
colors[-1] = C_MAIN                                  # 最长的柱子换个色，引导视线
bars = ax.barh(by_cat.index, by_cat.values, color=colors)

for b in bars:                                        # 柱子上标数值
    ax.text(b.get_width() + by_cat.max() * 0.01, b.get_y() + b.get_height() / 2,
            f"{b.get_width():,.0f}", va="center", fontsize=9)

top2_share = by_cat.nlargest(2).sum() / by_cat.sum()
ax.set_title(f"各品类 GMV：前两大品类合计占 {top2_share:.0%}（数码 {by_cat['数码'] / by_cat.sum():.0%}、"
             f"服饰 {by_cat['服饰'] / by_cat.sum():.0%}）", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("GMV（元）")
ax.set_xlim(0, by_cat.max() * 1.15)
ax.grid(True, axis="x", alpha=0.3, linestyle="--")
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(OUT / "02_品类GMV.png")
plt.close(fig)
print("已存 02_品类GMV.png")

# ============================================================ 3. 直方图
fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(valid["amount"], bins=40, color=C_MAIN, alpha=0.85, edgecolor="white")

mean_v = valid["amount"].mean()
ax.axvline(mean_v, color=C_ACC, linestyle="--", linewidth=2)
ax.text(mean_v * 1.03, ax.get_ylim()[1] * 0.85, f"均值 {mean_v:.0f}", color=C_ACC, fontsize=10)

ax.set_title("订单金额分布：典型的右偏长尾", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("单笔订单金额（元）")
ax.set_ylabel("订单数")
ax.grid(True, axis="y", alpha=0.3, linestyle="--")
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(OUT / "03_订单金额分布.png")
plt.close(fig)
print("已存 03_订单金额分布.png")

# ============================================================ 4. 箱线图
fig, ax = plt.subplots(figsize=(8, 4.2))
data_box = [valid.loc[valid["channel"] == c, "amount"].values for c in ["天猫", "京东", "抖音", "私域"]]
bp = ax.boxplot(data_box, labels=["天猫", "京东", "抖音", "私域"], patch_artist=True,
                medianprops={"color": C_ACC, "linewidth": 2}, showfliers=False)
for patch in bp["boxes"]:
    patch.set_facecolor("#CBD9E8")
    patch.set_edgecolor(C_MAIN)

med = valid.groupby("channel")["amount"].median()
ax.set_title(f"各渠道客单价：中位数都在 {med.min():.0f}~{med.max():.0f} 元区间，"
             f"渠道差异不在客单价", fontsize=13, fontweight="bold", pad=12)
ax.set_ylabel("订单金额（元）")
ax.grid(True, axis="y", alpha=0.3, linestyle="--")
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(OUT / "04_渠道客单价箱线.png")
plt.close(fig)
print("已存 04_渠道客单价箱线.png")

# ============================================================ 5. Seaborn 热力图
import seaborn as sns

pt = merged.pivot_table(index="channel", columns="category", values="amount", aggfunc="sum", fill_value=0)

fig, ax = plt.subplots(figsize=(8.5, 4))
sns.heatmap(pt, annot=True, fmt=",.0f", cmap="Blues", linewidths=0.5,
            cbar_kws={"label": "GMV（元）"}, ax=ax, annot_kws={"fontsize": 8})
ax.set_title("渠道 × 品类 GMV 热力图", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("")
ax.set_ylabel("")
fig.savefig(OUT / "05_渠道品类热力图.png")
plt.close(fig)
print("已存 05_渠道品类热力图.png")

# ============================================================ 6. 仪表盘
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
fig.suptitle("会员商城 2024 年经营概览", fontsize=16, fontweight="bold")

# 左上：月度趋势
ax = axes[0, 0]
ax.plot(monthly.index, monthly.values, marker="o", color=C_MAIN, linewidth=1.8, markersize=4)
ax.set_title("月度 GMV", fontsize=11)
ax.set_xticks([1, 4, 7, 10])
ax.grid(alpha=0.3, linestyle="--")

# 右上：品类占比
ax = axes[0, 1]
top_cat = merged.groupby("category")["amount"].sum().sort_values(ascending=False)
ax.pie(top_cat.values, labels=top_cat.index, autopct="%1.1f%%", startangle=90,
       colors=sns.color_palette("Blues_r", len(top_cat)), textprops={"fontsize": 9})
ax.set_title("品类 GMV 占比", fontsize=11)

# 左下：渠道订单量
ax = axes[1, 0]
ch = valid["channel"].value_counts()
ax.bar(ch.index, ch.values, color=C_MAIN, width=0.6)
ax.set_title("渠道订单量", fontsize=11)
ax.grid(alpha=0.3, axis="y", linestyle="--")

# 右下：周内规律（按"每天"的平均，不能直接加总 —— 周一有 53 天、周六只有 52 天）
ax = axes[1, 1]
daily = valid.groupby(valid["order_date"].dt.normalize())["amount"].sum()
wd_avg = daily.groupby(daily.index.dayofweek).mean()
we_avg = wd_avg[[5, 6]].mean()
wk_avg = wd_avg[[0, 1, 2, 3, 4]].mean()
ax.bar(["一", "二", "三", "四", "五", "六", "日"], wd_avg.values,
       color=[C_GRAY] * 5 + [C_ACC] * 2, width=0.6)
ax.set_title(f"周内日均 GMV：周末比工作日高 {(we_avg / wk_avg - 1):.0%}", fontsize=11)
ax.grid(alpha=0.3, axis="y", linestyle="--")

for a in axes.flat:
    a.spines[["top", "right"]].set_visible(False)

fig.tight_layout()
fig.savefig(OUT / "00_经营概览仪表盘.png", dpi=150)
plt.close(fig)
print("已存 00_经营概览仪表盘.png")

# ============================================================ 7. Top10 商品
top10 = merged.groupby("product_name")["amount"].sum().nlargest(10).sort_values()
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.barh(top10.index, top10.values, color=C_MAIN)
for i, v in enumerate(top10.values):
    ax.text(v + top10.max() * 0.01, i, f"{v:,.0f}", va="center", fontsize=9)
ax.set_title("GMV 前 10 商品", fontsize=13, fontweight="bold", pad=12)
ax.set_xlabel("GMV（元）")
ax.set_xlim(0, top10.max() * 1.18)
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(OUT / "06_TOP10商品.png")
plt.close(fig)
print("已存 06_TOP10商品.png")

print(f"\n全部图表已存入：{OUT}")

"""
讲解

1) 选图的判断顺序（先问"我要说明什么关系"）
   随时间变化      → 折线图
   比较几个类别    → 条形图（类别名长就用横向 barh）
   看分布形状      → 直方图
   看分布 + 离群   → 箱线图
   看两个变量的关系 → 散点图
   看两个维度交叉  → 热力图 / 透视表
   看构成比例      → 饼图（类别 ≤ 5 个才用，多了用条形图）

2) 一张图能被一句话概括，才算画对了
   本课 6 张图的标题都是结论（而且数字是代码算出来再填进去的），不是"月度GMV图"这种废话标题。
   你把标题写成结论，读者 3 秒就懂；写成名词，读者要自己找结论。
   注意：标题里的数字最好用 f-string 从数据里算出来，别手写死 ——
   数据一更新，手写的标题就变成假话了（我第一版就差点这么干）。

3) 让图变"专业"的 5 个小动作（成本极低，效果极大）
   · 去掉上、右边框：spines[["top","right"]].set_visible(False)
   · 网格线调淡：grid(alpha=0.3, linestyle="--")
   · 关键数据点上标数值或注释：annotate / ax.text
   · 只给最重要的那一根柱子换颜色：引导读者视线
   · 统一配色：全篇最多 3 个颜色

4) 中文字体的坑
   报 "Glyph missing" 或显示方块，就是字体没设对。
   Windows：Microsoft YaHei
   macOS：PingFang SC 或 Arial Unicode MS
   Linux：Noto Sans CJK SC
   设完还要 plt.rcParams["axes.unicode_minus"] = False，否则负号也是方块。

5) savefig 的两个必备参数
   dpi=150 以上（150 用于屏幕，300 用于打印/放进简历）
   bbox_inches="tight"（不然存出来四周一圈大白边）

小挑战
1. 把 01 折线图改成"月度订单数 + 月度 GMV"双轴图（提示：ax.twinx()）。
2. 画一张散点图：横轴 UV、纵轴 GMV（用 web_traffic.csv），并按是否大促日上不同颜色。
3. 把 05 热力图改成"占比"而不是绝对值（每行除以行和）。
4. 给仪表盘换一套配色（提示：sns.set_palette），看气质变化。
5. 把 6 张图导出成 300dpi，量一下文件大小 —— 这就是简历里能放的那几张。
"""
