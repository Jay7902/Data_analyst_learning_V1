# -*- coding: utf-8 -*-
"""
make_data.py —— 生成数据分析课程用的 CSV 数据集

一次运行，在 data/ 目录下产出全部练习数据。
随机种子固定（20261110），每次生成结果完全一样，方便核对答案。

业务设定：一家"会员制线上商城"2024 年全年数据（重复购、有 618 和双11 两个大促）。
"""

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(20261110)

# ---------------------------------------------------------------- 1. 学生成绩（40 人）
SURNAME = list("赵钱孙李周吴郑王冯陈褚卫蒋沈韩杨朱秦尤许何吕施张孔曹严华金魏陶姜")
GIVEN = ["明", "华", "芳", "敏", "静", "磊", "洋", "婷", "强", "曦",
         "宇", "琳", "浩", "悦", "欣", "哲", "怡", "轩", "然", "嘉"]
KIND = ["子涵", "雨桐", "梓萱", "亦辰", "思远", "书瑶", "家豪", "佳琪", "俊杰", "文博"]

names = []
while len(names) < 40:
    s = rng.choice(SURNAME) + rng.choice(GIVEN)
    if rng.random() < 0.35:
        s += rng.choice(KIND)[1]
    if s not in names:
        names.append(s)

cls = rng.choice(["A", "B", "C"], size=40, p=[0.4, 0.35, 0.25])
gender = rng.choice(["男", "女"], size=40, p=[0.52, 0.48])

# 让 python 成绩与数学成绩有中等正相关，方便后面讲相关系数
base = rng.normal(72, 11, 40)
math = np.clip(np.round(base + rng.normal(0, 5, 40)), 35, 100).astype(int)
python_score = np.clip(np.round(base + rng.normal(3, 6, 40)), 35, 100).astype(int)
english = np.clip(np.round(rng.normal(70, 13, 40)), 30, 100).astype(int)
attendance = np.round(rng.uniform(0.62, 1.0, 40), 2)

students = pd.DataFrame({
    "student_id": [f"S{i:03d}" for i in range(1, 41)],
    "name": names,
    "class": cls,
    "gender": gender,
    "math": math,
    "english": english,
    "python_score": python_score,
    "attendance": attendance,
})
students.to_csv(DATA / "students_scores.csv", index=False, encoding="utf-8-sig")

# ------------------------------------------------- 2. 故意弄脏的成绩表（清洗练习用）
dirty = students.copy()

for col in ["math", "english", "python_score"]:          # 空值
    dirty.loc[rng.choice(dirty.index, 4, replace=False), col] = np.nan

dirty = pd.concat([dirty, dirty.iloc[[0, 7, 19]]], ignore_index=True)   # 重复行

dirty["class"] = dirty["class"].astype(object)           # 班级写法不统一
pos = rng.choice(dirty.index, 8, replace=False)
dirty.loc[pos[:3], "class"] = "a"
dirty.loc[pos[3:5], "class"] = " B"
dirty.loc[pos[5:7], "class"] = "C "
dirty.loc[pos[7], "class"] = None

dirty["python_score"] = dirty["python_score"].astype(object)   # 分数混进文字
pos = rng.choice(dirty.index, 5, replace=False)
dirty.loc[pos, "python_score"] = dirty.loc[pos, "python_score"].astype(str) + "分"

dirty.loc[rng.choice(dirty.index, 3, replace=False), "name"] = "  小林 "   # 姓名空格
dirty.loc[2, "name"] = None
dirty.loc[4, "attendance"] = 12.0                        # 离谱值
dirty.loc[9, "attendance"] = -0.1

dirty.to_csv(DATA / "students_scores_dirty.csv", index=False, encoding="utf-8-sig")

# ---------------------------------------------------------------- 3. 商品表（30 个 SKU）
CATALOG = [
    # (品类, 商品名, 标价)
    ("数码", "无线蓝牙耳机", 299), ("数码", "机械键盘", 459), ("数码", "27英寸显示器", 1099),
    ("数码", "移动电源", 149), ("数码", "智能手环", 249),
    ("服饰", "纯棉圆领T恤", 89), ("服饰", "轻薄羽绒服", 599), ("服饰", "直筒牛仔裤", 259),
    ("服饰", "运动跑鞋", 429), ("服饰", "针织开衫", 219),
    ("家居", "记忆棉枕头", 129), ("家居", "香薰蜡烛", 79), ("家居", "收纳箱三件套", 119),
    ("家居", "四件套床品", 399), ("家居", "桌面置物架", 89),
    ("美妆", "氨基酸洁面", 89), ("美妆", "保湿精华液", 259), ("美妆", "防晒霜SPF50", 129),
    ("美妆", "口红礼盒", 299), ("美妆", "面膜10片装", 99),
    ("食品", "挂耳咖啡", 69), ("食品", "每日坚果", 79), ("食品", "黑巧克力", 45),
    ("食品", "低脂燕麦片", 39), ("食品", "冻干水果干", 29),
    ("图书", "数据分析实战", 79), ("图书", "Python编程入门", 89), ("图书", "统计学图鉴", 68),
    ("图书", "经济学通识", 59), ("图书", "写作这回事", 45),
]
rows = []
for i, (cat, name, price) in enumerate(CATALOG, start=1):
    cost = round(price * rng.uniform(0.38, 0.62), 2)
    rows.append({
        "product_id": f"P{i:03d}",
        "product_name": name,
        "category": cat,
        "cost": cost,
        "list_price": float(price),
    })
products = pd.DataFrame(rows)
products.to_csv(DATA / "mall_products.csv", index=False, encoding="utf-8-sig")

# ---------------------------------------------------------------- 4. 客户表（800 人）
cities = ["福州", "厦门", "上海", "北京", "杭州", "广州", "深圳", "成都", "武汉", "南京"]
city = rng.choice(cities, 800, p=[0.16, 0.11, 0.14, 0.13, 0.12, 0.10, 0.09, 0.06, 0.05, 0.04])
reg = np.datetime64("2023-01-01") + rng.integers(0, 640, 800).astype("timedelta64[D]")
customers = pd.DataFrame({
    "customer_id": [f"C{i:04d}" for i in range(1, 801)],
    "register_date": pd.to_datetime(reg).strftime("%Y-%m-%d"),
    "city": city,
    "age": np.clip(np.round(rng.normal(30, 7, 800)), 18, 58).astype(int),
    "gender": rng.choice(["男", "女"], 800, p=[0.44, 0.56]),
    "member_level": rng.choice(["普通", "白银", "黄金", "铂金"], 800, p=[0.55, 0.25, 0.15, 0.05]),
})
customers.to_csv(DATA / "mall_customers.csv", index=False, encoding="utf-8-sig")

# ---------------------------------------------------------------- 5. 订单表（4200 单）
N = 4200
# 下单频次用帕累托分布：少数人反复买，才能做 RFM 分层
w = rng.pareto(1.7, 800) + 0.15
w = w / w.sum()
cust_ids = rng.choice(customers["customer_id"].to_numpy(), N, p=w)

# 日期：全年 + 周末加权（零售店周末单量本来就更集中）+ 618 / 双11 两个大促峰
all_days = pd.date_range("2024-01-01", "2024-12-31")
w_day = np.where(all_days.weekday >= 5, 1.38, 1.0)
w_day = w_day / w_day.sum()
d = pd.Series(all_days[rng.choice(len(all_days), N, p=w_day)])
promo = rng.random(N) < 0.20
d[promo] = pd.to_datetime("2024-11-11") + pd.to_timedelta(rng.integers(-3, 4, promo.sum()), unit="D")
promo2 = (~promo) & (rng.random(N) < 0.14)
d[promo2] = pd.to_datetime("2024-06-18") + pd.to_timedelta(rng.integers(-2, 3, promo2.sum()), unit="D")

prod = products.sample(N, replace=True, random_state=7).reset_index(drop=True)
qty = rng.integers(1, 4, N)

orders = pd.DataFrame({
    "order_id": [f"SO2024{i:05d}" for i in range(1, N + 1)],
    "order_date": d.dt.strftime("%Y-%m-%d").to_numpy(),
    "customer_id": cust_ids,
    "product_id": prod["product_id"].to_numpy(),
    "quantity": qty,
    "unit_price": np.round(prod["list_price"].to_numpy() * rng.normal(1.0, 0.04, N), 0),
    "discount_rate": rng.choice([0.0, 0.05, 0.1, 0.15, 0.2], N, p=[0.35, 0.2, 0.22, 0.13, 0.10]),
    "channel": rng.choice(["天猫", "京东", "抖音", "私域"], N, p=[0.36, 0.26, 0.26, 0.12]),
    "status": rng.choice(["已完成", "已退货", "待付款"], N, p=[0.86, 0.08, 0.06]),
})
orders.loc[rng.choice(orders.index, 180, replace=False), "discount_rate"] = np.nan   # 折扣缺失
orders = orders.sort_values("order_date").reset_index(drop=True)
orders.to_csv(DATA / "mall_orders.csv", index=False, encoding="utf-8-sig")

# ---------------------------------------------------------------- 6. 每日流量表（366 天）
dates = pd.date_range("2024-01-01", "2024-12-31", freq="D")
n = len(dates)
week_amp = np.where(dates.weekday >= 5, 1.3, 1.0)
pv = np.clip(rng.normal(950, 160, n) * week_amp, 380, None).round()
uv = np.round(pv * rng.uniform(0.40, 0.50, n))
o_d = np.round(uv * rng.uniform(0.023, 0.027, n))
gmv = np.round(o_d * rng.uniform(300, 360, n), 2)

for p_ in ["2024-06-17", "2024-06-18", "2024-06-19", "2024-11-10", "2024-11-11", "2024-11-12", "2024-12-12"]:
    i = dates.get_loc(p_)
    pv[i] *= int(rng.integers(3, 6))
    uv[i] *= int(rng.integers(2, 4))
    o_d[i] *= int(rng.integers(3, 5))
    gmv[i] *= float(rng.uniform(2.6, 4.0))

traffic = pd.DataFrame({
    "date": dates.strftime("%Y-%m-%d"),
    "pv": pv.astype(int),
    "uv": uv.astype(int),
    "orders": o_d.astype(int),
    "gmv": np.round(gmv, 2),
})
traffic.to_csv(DATA / "web_traffic.csv", index=False, encoding="utf-8-sig")

print("已生成：")
for f in sorted(DATA.glob("*.csv")):
    print(f"  {f.name:<28} {len(pd.read_csv(f)):>5} 行")
