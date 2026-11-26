"""
l1_numpy.py —— 数据分析第 1 课：NumPy（所有数值计算的地基）

为什么要先学 NumPy
pandas、matplotlib、scikit-learn 底层全都用它。它只干一件事：
把一堆数字变成一个"数组"，然后对整组数字一次性做运算 —— 不用写 for 循环。

本课用 data/web_traffic.csv（366 天的店铺流量）来练，边学边算真实指标。

题目
1. 把 CSV 里的 pv / uv / orders / gmv 读成 NumPy 数组，看形状和类型。
2. 算全年总 PV、日均 UV、全年 GMV、平均客单价。
3. 找出 GMV 最高的那天是第几天。
4. 计算 UV 和 GMV 的相关系数。
5. 用布尔索引，数一下 GMV 超过 1 万的有几天。
"""

import numpy as np
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
print(DATA)
for f in DATA.glob("*.csv"): print(f.name)
# ============================================================ 1. 造数组
print("=" * 60)
print("1. 数组基础：np.array / shape / dtype")

scores = np.array([85, 92, 78, 96, 61])
print("一维数组：", scores)
print("形状 shape：", scores.shape)  # (5,) 表示 5 个元素
print("维度 ndim：", scores.ndim)  # 1
print("类型 dtype：", scores.dtype)  # int64，全是整数

# 常用"批量造数"的函数
print("\nzeros(3)：", np.zeros(3))  # 3 个 0
print("ones((2, 3))：\n", np.ones((2, 3)))  # 2 行 3 列的 1
print("arange(0, 10, 3)：", np.arange(0, 10, 3))  # 0 3 6 9
print("linspace(0, 1, 5)：", np.linspace(0, 1, 5))  # 0 到 1 均分 5 个点

# ============================================================ 2. 读真实数据
print("\n" + "=" * 60)
print("2. 读 CSV：np.loadtxt")

csv = DATA / "web_traffic.csv"
# date,pv,uv,orders,gmv —— 第 0 列是日期（字符串），所以只取 1~4 列
raw = np.loadtxt(csv, delimiter=",", skiprows=1, usecols=(1, 2, 3, 4))
print("整体形状：", raw.shape, "→ 366 天 × 4 个指标")
print("前 3 天：\n", raw[:3])

pv, uv, orders, gmv = raw[:, 0], raw[:, 1], raw[:, 2], raw[:, 3]
print("pv 是第 0 列，共", pv.size, "个值；uv 是第 1 列")

# ============================================================ 3. 聚合计算
print("\n" + "=" * 60)
print("3. 聚合：一次算完一整列")

print(f"全年总 PV      : {pv.sum():,.0f}")
print(f"日均 UV        : {uv.mean():,.0f}")
print(f"全年 GMV       : {gmv.sum():,.0f}")
print(f"日均 GMV       : {gmv.mean():,.0f}")
print(f"平均客单价     : {(gmv.sum() / orders.sum()):.0f} 元")
print(f"GMV 标准差     : {gmv.std():,.0f}  ← 越大说明每天波动越大")

# axis 参数：二维数组按行/按列汇总
print("\n四个指标各自的均值（axis=0 按列算）：", np.round(raw.mean(axis=0), 2))
print("第 1 天四个指标（axis=1 按行算）：", raw[0])

# ============================================================ 4. 找最大值
print("\n" + "=" * 60)
print("4. 找最大值：max / argmax")

max_gmv = gmv.max()
max_idx = gmv.argmax()  # 返回的是"位置序号"，从 0 开始
print(f"全年 GMV 最高一天：第 {max_idx + 1} 天（索引 {max_idx}），金额 {max_gmv:,.0f}")
print(f"那一天 PV={pv[max_idx]:,.0f}，UV={uv[max_idx]:,.0f}")

# ============================================================ 5. 布尔索引
print("\n" + "=" * 60)
print("5. 布尔索引：用条件筛数据")

mask = gmv > 10000  # 得到一串 True / False
print("前 10 天的判断结果：", mask[:10])
print(f"GMV 超过 1 万的天数：{mask.sum()} 天")  # True 会被当成 1 求和
print("这些天的 GMV：", np.round(gmv[mask]).astype(int))
print(f"这 {mask.sum()} 天贡献了全年 {(gmv[mask].sum() / gmv.sum()):.1%} 的 GMV")

# 多条件：用 & | ~，每个条件都要加括号
big = (gmv > 8000) & (uv > 500)
print(f"\nGMV>8000 且 UV>500 的天数：{big.sum()}")

# ============================================================ 6. 广播
print("\n" + "=" * 60)
print("6. 广播：数组和标量、不同形状的数组直接运算")

# 需求：把 GMV 换算成"万元"，整列除以 10000，不需要循环
gmv_wan = gmv / 10000
print("前 5 天 GMV（万元）：", np.round(gmv_wan[:5], 2))

# 二维减一维：每天四个指标减去"各自全年均值"，得到偏离度
deviation = raw - raw.mean(axis=0)
print("前 2 天的偏离度：\n", np.round(deviation[:2], 1))

# ============================================================ 7. 相关性
print("\n" + "=" * 60)
print("7. 相关系数：np.corrcoef")

corr = np.corrcoef(uv, gmv)[0, 1]
print(f"UV 与 GMV 的相关系数 = {corr:.3f}")
print("越接近 1 表示同涨同跌；接近 0 表示基本无关；负数表示此消彼长。")

# ============================================================ 8. where / clip
print("\n" + "=" * 60)
print("8. 条件替换：np.where / np.clip")

label = np.where(gmv > 8000, "大促日", "平常日")  # 三元运算的数组版
print("前 10 天标签：", label[:10])
print("各标签天数：", dict(zip(*np.unique(label, return_counts=True))))

# clip 把超出范围的数截断，处理异常值最省事
clean_gmv = np.clip(gmv, 0, 12000)
print(f"截断前最大 {gmv.max():,.0f} → 截断后最大 {clean_gmv.max():,.0f}")

# ============================================================ 9. 随机数
print("\n" + "=" * 60)
print("9. 随机数：模拟与抽样")

rng = np.random.default_rng(42)  # 42 是种子，固定后每次结果一样
print("10 个标准正态随机数：", np.round(rng.normal(0, 1, 10), 2))
print("抽 5 天做样本：", rng.choice(np.arange(366), 5, replace=False))

"""
讲解

1) 数组 vs 列表
   列表要算平均值得写循环；数组 `scores.mean()` 一行搞定，速度快几十倍。
   数据量上万行时，这个差距就是"能跑"和"跑不动"的区别。

2) 三个最该记住的属性
   .shape → 形状，永远是 (行数, 列数) 这个顺序
   .dtype → 元素类型，int64 / float64 / object
   .ndim  → 几维

3) 索引与切片（和列表一样，但多一维）
   a[0]      第 0 个
   a[-1]     最后一个
   a[1:4]    第 1~3 个（含头不含尾）
   b[0, 1]   二维的第 0 行第 1 列
   b[:, 0]   所有行的第 0 列（这就是取一整列）
   b[0, :]   第 0 行的所有列

4) 聚合函数的 axis
   axis=0 沿着"行"的方向压扁 → 得到每一列的汇总（结果是列数个值）
   axis=1 沿着"列"的方向压扁 → 得到每一行的汇总（结果是行数个值）
   记不住就想：axis 是"要被消掉的那个维度"。

5) 布尔索引是数据分析里最常用的动作
   `gmv[gmv > 10000]` 等于 SQL 的 WHERE gmv > 10000。
   多个条件必须用 & | ~，不能写 and or，且每个条件都要括号：
   `(gmv > 8000) & (uv > 500)`

6) 这次算出来的业务结论（先记住，第 5 课要画出来）
   全年 366 天里只有十来天 GMV 破万，但这十几天就吃掉了全年三分之一左右的 GMV。
   再配合月度数据看（第 4 课会算），6 月和 11 月这两个大促月合计占 43%。
   → 这是一家典型的"大促驱动"型店铺：日常流水平稳，钱高度集中在几个节点。
   这类店铺的运营重点不是"每天多卖一点"，而是"把大促的承接能力做扎实"。

小挑战
1. 算 pv 的中位数（提示：np.median(pv)），和均值比，哪个大？为什么？
2. 算全年 UV 的 95 分位数（np.percentile(uv, 95)），解释它代表什么。
3. 用 order = np.argsort(gmv)[-5:] 找出 GMV 最高的 5 天，打印这 5 天的 GMV。
4. 算 gmv 的"日均环比"：把 gmv[1:] 除以 gmv[:-1] 再减 1，看最大涨幅是多少。
"""
