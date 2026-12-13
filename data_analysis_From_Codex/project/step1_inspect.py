"""
step1_inspect.py —— 阶段 1：数据体检 + 清洗（这一版我写好了）

你只需要做三件事：
  1. 运行它，看它打印什么
  2. 逐行读代码，确保每一行你都能说出"为什么"
  3. 读 output/01_数据体检报告.md，那份报告就是 M5 最终报告的第一章雏形

产出：
  output/clean_orders.csv       干净的订单宽表（后续所有分析都用它）
  output/01_数据体检报告.md      机器自动写出的体检报告
"""

from pathlib import Path
import pandas as pd

# ---------------------------------------------------------------- 路径
ROOT = Path(__file__).resolve().parents[1]          # data_analysis_From_Codex/
DATA = ROOT / "data"
OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(exist_ok=True)

pd.set_option("display.width", 170)
pd.set_option("display.unicode.east_asian_width", True)

lines = []          # 收集要写进 markdown 报告的段落


def log(text=""):
    """同时打印到屏幕、写进报告"""
    print(text)
    lines.append(text)


# ============================================================ 1. 读进来
log("## 一、数据体检")
log()
log("### 1.1 三张表规模")

orders = pd.read_csv(DATA / "mall_orders.csv")
products = pd.read_csv(DATA / "mall_products.csv")
customers = pd.read_csv(DATA / "mall_customers.csv")

for name, df in [("订单表", orders), ("商品表", products), ("客户表", customers)]:
    log(f"- {name}：{df.shape[0]} 行 × {df.shape[1]} 列")

# ============================================================ 2. 五个必查项
log()
log("### 1.2 五个必查项（每一项都可能让后面的结论全错）")

# (1) 主键是否唯一
log()
log(f"**[1] 主键唯一性**：order_id 唯一 = `{orders['order_id'].is_unique}`；"
    f"商品主键唯一 = `{products['product_id'].is_unique}`；"
    f"客户主键唯一 = `{customers['customer_id'].is_unique}`")

# (2) 空值
null_stat = orders.isna().sum()
null_stat = null_stat[null_stat > 0]
log()
log(f"**[2] 空值**：订单表里有空值的列 —— " +
    "、".join(f"{c}（{n} 个）" for c, n in null_stat.items()))

# (3) 类型
log()
log(f"**[3] 类型**：order_date 读进来是 `{orders['order_date'].dtype}`，"
    f"不是日期型 —— 这样没法按年月分组，必须先转。")

# (4) 枚举值是否规范
log()
log(f"**[4] 枚举值**：status 有 {orders['status'].nunique()} 种取值 "
    f"{sorted(orders['status'].unique())}，"
    f"channel 有 {orders['channel'].nunique()} 种，"
    f"category 有 {products['category'].nunique()} 种。没有错别字和大小写问题。")

# (5) 外键能否匹配
log()
miss_p = (~orders["product_id"].isin(products["product_id"])).sum()
miss_c = (~orders["customer_id"].isin(customers["customer_id"])).sum()
log()
log(f"**[5] 外键完整性**：订单里找不到对应商品的 {miss_p} 行，"
    f"找不到对应客户的 {miss_c} 行 —— 都为 0 才能放心 merge。")

# ============================================================ 3. 口径确认
log()
log("### 1.3 口径确认：先决定「哪些行算钱」")

status_cnt = orders["status"].value_counts()
log()
log("订单状态分布：")
log()
log("| 状态 | 订单数 | 占比 | 是否计入 GMV |")
log("|---|---|---|---|")
for s, n in status_cnt.items():
    ratio = n / len(orders)
    included = "是" if s == "已完成" else "否"
    log(f"| {s} | {n} | {ratio:.1%} | {included} |")

log()
log(f"**结论**：4200 单里只有 {status_cnt['已完成']} 单可以计入 GMV。"
    f"如果把退货和待付款也算进去，GMV 会虚高 "
    f"{(1 - status_cnt['已完成'] / len(orders)):.1%} —— 这个坑线上业务天天踩。")

# ============================================================ 4. 清洗
log()
log("## 二、清洗")

clean = orders.copy()

# (1) 日期转类型
clean["order_date"] = pd.to_datetime(clean["order_date"])

# (2) 折扣缺失：业务假设"没填 = 没打折"
n_null_disc = clean["discount_rate"].isna().sum()
clean["discount_rate"] = clean["discount_rate"].fillna(0)
log()
log(f"- 折扣率缺失 {n_null_disc} 个，按「未打折」补 0（不选均值补，因为打折率是离散的 5 档）")

# (3) 算金额
clean["amount"] = (clean["quantity"] * clean["unit_price"] * (1 - clean["discount_rate"])).round(2)

# (4) 只保留有效订单
n_all = len(clean)
clean = clean[clean["status"] == "已完成"].copy()
clean = clean.drop(columns=["status"])
log(f"- 剔除退货/待付款 {n_all - len(clean)} 单，保留有效订单 {len(clean)} 单")

# (5) merge 维度表，扩成宽表
clean = clean.merge(products, on="product_id", how="left", validate="many_to_one")
clean = clean.merge(
    customers[["customer_id", "city", "age", "gender", "member_level", "register_date"]],
    on="customer_id", how="left", validate="many_to_one",
)
n_before_merge = clean["order_id"].nunique()
assert clean["order_id"].is_unique, "merge 后订单号重复了 —— 维度表主键不唯一，金额会被重复计算"
log(f"- 合并商品表 + 客户表，仍为 {len(clean)} 行 / {n_before_merge} 个订单（行数不变才算对）")

# (6) 算毛利
clean["profit"] = ((clean["unit_price"] * (1 - clean["discount_rate"]) - clean["cost"])
                   * clean["quantity"]).round(2)

# (7) 加时间派生列
clean["month"] = clean["order_date"].dt.month
clean["weekday"] = clean["order_date"].dt.dayofweek
clean["is_weekend"] = clean["weekday"] >= 5

cols = ["order_id", "order_date", "month", "weekday", "is_weekend",
        "customer_id", "city", "age", "gender", "member_level",
        "product_id", "product_name", "category",
        "quantity", "unit_price", "discount_rate", "amount", "cost", "profit", "channel"]
clean = clean[cols].sort_values("order_date").reset_index(drop=True)

out_csv = OUT / "clean_orders.csv"
clean.to_csv(out_csv, index=False, encoding="utf-8-sig")
log()
log(f"- 已输出 `clean_orders.csv`：{clean.shape[0]} 行 × {clean.shape[1]} 列")

# ============================================================ 5. 基线指标
log()
log("## 三、基线指标（后面每一步都要能和这里对上）")

gmv = clean["amount"].sum()
orders_n = clean["order_id"].nunique()
cust_n = clean["customer_id"].nunique()
aov = gmv / orders_n
profit = clean["profit"].sum()
margin = profit / gmv
buy_freq = orders_n / cust_n

kpi = {
    "全年 GMV（元）": f"{gmv:,.0f}",
    "有效订单数": f"{orders_n:,}",
    "有效客户数": f"{cust_n:,}",
    "客单价 AOV（元）": f"{aov:.0f}",
    "毛利（元）": f"{profit:,.0f}",
    "毛利率": f"{margin:.1%}",
    "人均下单次数": f"{buy_freq:.2f}",
}
log()
log("| 指标 | 数值 |")
log("|---|---|")
for k, v in kpi.items():
    log(f"| {k} | {v} |")

log()
log(f"**这就是你项目的基线**：全年 GMV {gmv / 10000:.1f} 万，{cust_n} 个客户人均买 {buy_freq:.1f} 次。")
log()
log("> 记住这 7 个数字。M2 之后你自己算出来的任何汇总表，加总后都必须能对回这里，"
    "对不上就是口径错了 —— 这是自查最快的办法。")

# ============================================================ 6. 写报告
report = OUT / "01_数据体检报告.md"
content = "# 数据体检报告（阶段 M1）\n\n" + "\n".join(lines) + "\n"
report.write_text(content, encoding="utf-8")

print(f"\n{'=' * 60}")
print(f"报告已写入：{report}")
print(f"宽表已写入：{out_csv}")
print(f"{'=' * 60}")
print("\n下一步（M2）：用 clean_orders.csv 算月度 / 渠道 / 品类的核心指标。")
print("打开 analysis_1.py 看验收标准，先自己写一版发我。")
