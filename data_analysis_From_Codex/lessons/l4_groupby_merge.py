"""
l4_groupby_merge.py —— 数据分析第 4 课：分组、合并、时间（正式进入"分析"）

前 3 课是"整理数据"，这一课开始"回答问题"。
三个核心动作：
  groupby      按某个维度分桶，算每桶的指标        （SQL 的 GROUP BY）
  merge        把分散在多张表的字段拼到一起        （SQL 的 JOIN）
  时间处理     把日期拆成年/月/星期，看趋势        （分析的核心视角）

本课用商城的 3 张表：订单 / 商品 / 客户。这也是真实工作的常态 ——
数据永远散在多张表里。

题目
1. 算订单金额 amount = quantity × unit_price × (1 - discount_rate)。
2. 按渠道分组，算每个渠道的订单数、GMV、客单价。
3. 把商品表 merge 进订单，按品类算 GMV，并算占比。
4. 把客户表 merge 进订单，看哪个城市的客户贡献 GMV 最多。
5. 按月看 GMV 趋势，找出大促月。
6. 做一张"渠道 × 品类"的透视表。
"""

import pandas as pd
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
pd.set_option("display.width", 170)
pd.set_option("display.unicode.east_asian_width", True)

# ============================================================ 1. 三张表登场
print("=" * 60)
print("1. 三张表：订单是「事实表」，商品/客户是「维度表」")

orders = pd.read_csv(DATA / "mall_orders.csv")
products = pd.read_csv(DATA / "mall_products.csv")
customers = pd.read_csv(DATA / "mall_customers.csv")

print("订单表：", orders.shape, "| 商品表：", products.shape, "| 客户表：", customers.shape)
print("\n订单表前 3 行：")
print(orders.head(3))

# ============================================================ 2. 算金额
print("\n" + "=" * 60)
print("2. 算金额：折扣是缺失的，要先处理")

print("折扣率空值：", orders["discount_rate"].isna().sum(), "个")
print("业务假设：没填折扣 = 没打折（按 0 处理）")
orders["discount_rate"] = orders["discount_rate"].fillna(0)

orders["amount"] = orders["quantity"] * orders["unit_price"] * (1 - orders["discount_rate"])
orders["amount"] = orders["amount"].round(2)
print("\n加完 amount 列：")
print(orders[["order_id", "quantity", "unit_price", "discount_rate", "amount"]].head(4))

# ============================================================ 3. 分组
print("\n" + "=" * 60)
print("3. groupby：按渠道分桶")

# 关键判断：算 GMV 只用"已完成"的单，退货和待付款不能算进销售额
valid = orders[orders["status"] == "已完成"].copy()
print(f"全部 {len(orders)} 单 → 有效 {len(valid)} 单，"
      f"剔除 {(len(orders) - len(valid))} 单退货/未付款")

by_channel = valid.groupby("channel").agg(
    订单数=("order_id", "count"),
    GMV=("amount", "sum"),
    客单价=("amount", "mean"),
)
by_channel["GMV占比"] = (by_channel["GMV"] / by_channel["GMV"].sum()).round(3)
by_channel["GMV"] = by_channel["GMV"].round(0)
by_channel = by_channel.sort_values("GMV", ascending=False)
print(by_channel)

# agg 里的写法："新列名 = (原列名, '函数名')"
# count 数订单数、sum 求和、mean 求均值、nunique 数去重客户数

print("\n每个渠道的客户数也看一下：")
print(valid.groupby("channel").agg(
    客户数=("customer_id", "nunique"),
    人均订单数=("order_id", lambda s: round(s.size / valid.loc[s.index, "customer_id"].nunique(), 1)),
))

# ============================================================ 4. 合并表
print("\n" + "=" * 60)
print("4. merge：把商品表拼进订单表")

merged = valid.merge(products, on="product_id", how="left")
print("合并前行数：", len(valid), "→ 合并后行数：", len(merged))
print("商品名称为空的行（说明没匹配上）：", merged["product_name"].isna().sum())
print("\n合并后多了 4 列：", list(products.columns))

# merge 的三种 how
#   left  保留左表全部（最常用）
#   inner 只保留两表都有的
#   outer 全都保留，匹配不上的补空

by_cat = merged.groupby("category").agg(
    GMV=("amount", "sum"),
    销量=("quantity", "sum"),
    订单数=("order_id", "count"),
).sort_values("GMV", ascending=False)
by_cat["GMV占比"] = (by_cat["GMV"] / by_cat["GMV"].sum() * 100).round(1).astype(str) + "%"
by_cat["GMV"] = by_cat["GMV"].round(0)
print("\n各品类表现：")
print(by_cat)

# 算毛利：需要商品表里的 cost
merged["profit"] = (merged["unit_price"] * (1 - merged["discount_rate"]) - merged["cost"]) * merged["quantity"]
print(f"\n全店毛利：{merged['profit'].sum():,.0f} 元，"
      f"毛利率 {merged['profit'].sum() / merged['amount'].sum():.1%}")

# ============================================================ 5. 再合并一次
print("\n" + "=" * 60)
print("5. 链式合并：订单 + 客户，看城市维度")

full = merged.merge(customers, on="customer_id", how="left")
print("行数是否保持：", len(full) == len(valid))

by_city = full.groupby("city").agg(
    GMV=("amount", "sum"),
    客户数=("customer_id", "nunique"),
).sort_values("GMV", ascending=False).head(5)
by_city["人均GMV"] = (by_city["GMV"] / by_city["客户数"]).round(0)
print(by_city.round(0))

# ============================================================ 6. 时间维度
print("\n" + "=" * 60)
print("6. 时间处理：字符串 → 时间类型 → 拆出年月")

print("order_date 现在的类型：", valid["order_date"].dtype)
valid["order_date"] = pd.to_datetime(valid["order_date"])
print("转换后：", valid["order_date"].dtype)

valid["month"] = valid["order_date"].dt.month
valid["weekday"] = valid["order_date"].dt.dayofweek      # 0=周一，6=周日
valid["is_weekend"] = valid["weekday"] >= 5

monthly = valid.groupby("month").agg(GMV=("amount", "sum"), 订单数=("order_id", "count"))
monthly["GMV"] = monthly["GMV"].round(0)
monthly["环比"] = monthly["GMV"].pct_change().round(3)     # pct_change 算增长率
print("\n月度 GMV：")
print(monthly)

print(f"\n最猛的月份：{monthly['GMV'].idxmax()} 月，"
      f"GMV {monthly['GMV'].max():,.0f}，占全年 {monthly['GMV'].max() / monthly['GMV'].sum():.1%}")

print("\n周末 vs 工作日：")
print(valid.groupby("is_weekend").agg(GMV=("amount", "sum"), 订单数=("order_id", "count")).round(0))

# ============================================================ 7. 透视表
print("\n" + "=" * 60)
print("7. pivot_table：两个维度交叉看")

pt = pd.pivot_table(
    merged,
    values="amount",
    index="channel",
    columns="category",
    aggfunc="sum",
    fill_value=0,
).round(0)
print(pt)

print("\n加个 margins=True 看行合计：")
print(pd.pivot_table(merged, values="amount", index="channel",
                     aggfunc="sum", margins=True).round(0))

# ============================================================ 8. 交叉计数
print("\n" + "=" * 60)
print("8. crosstab：算占比、看结构")

print("客户等级 × 城市（取前 3 城）人数：")
print(pd.crosstab(customers["city"], customers["member_level"]).head(3))

print("\n各渠道的订单状态分布：")
print(pd.crosstab(orders["channel"], orders["status"]))

"""
讲解

1) 分析的骨架永远是这三步
   定口径（哪些行算数）→ 分维度（groupby 什么）→ 选指标（sum / mean / nunique）
   上面第 3 步我特意先筛 status == "已完成"。如果漏了这步，
   你的"GMV"里就混进了退货单，数字会虚高 —— 这是新手最常犯的错，也是面试官最爱问的点。

2) agg 的两种写法
   .agg({"amount": "sum"})                     → 列名就是 amount
   .agg(GMV=("amount", "sum"), 单数=("order_id", "count"))  → 可以自定义中文列名，推荐这种

3) merge 之后必查行数
   len(合并后) 应该等于 len(左表)。如果变多，说明右表有重复主键，
   同一单被匹配了多次，金额会被重复计算。这个检查只要 1 秒，能救你一个报告。

4) 时间的三个层次
   日 → 看异常波动（大促、故障）
   周 → 看周期规律（周末效应）
   月 → 看趋势和结构（增长/衰退）
   拿到任何带日期的数据，先把这三层都扫一遍，再决定讲哪个层面。

5) dt 访问器常用项
   .dt.year / .dt.month / .dt.day / .dt.dayofweek / .dt.quarter
   .dt.strftime("%Y-%m")   → 变回字符串，方便做标签

6) 本课的业务发现
   · 11 月单月占全年 GMV 的四分之一以上，6 月再加 18%，两个大促月合计 43% → 大促依赖极重
   · 品类上数码贡献最大（约 37%），但它客单价高、复购低；食品/图书件数多但金额小
   · 渠道 GMV 排序是天猫 > 抖音 > 京东 > 私域，抖音已经超过京东 —— 值得单独看内容转化
   · 周末日均 GMV 比工作日高约 14%，但个别工作日被大促日（618 / 双 11 及其前后几天）抬高，
     比较周内规律时应先把大促日剔掉再比，否则结论会被污染

小挑战
1. 算各渠道的"退货率"（退货单数 / 该渠道总单数），哪个渠道最该被盯？
2. 算每个品类的毛利率（profit / amount），哪个品类最赚钱？
3. 用 groupby 算"每个客户的订单数"，然后画个分布：只买 1 次的客户占多少？
4. 把 monthly 的 GMV 和第 1 课里 web_traffic 的 gmv 按 month 对一下，差多少？差在哪？
5. 用 pivot_table 做"月份 × 渠道"的 GMV，看 11 月是哪个渠道在发力。
"""
