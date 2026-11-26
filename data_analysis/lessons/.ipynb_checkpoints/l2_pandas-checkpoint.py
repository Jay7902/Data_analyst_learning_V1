"""
l2_pandas.py —— 数据分析第 2 课：pandas 入门（表格处理的主力）

NumPy 只会算数字。pandas 会读表格、按列名取数、按条件筛选、按组汇总 ——
你以后 90% 的时间都在用它。

两个核心数据结构
   Series     一列数据（带索引）
   DataFrame  一张表（多列 Series 拼起来）

本课用 data/students_scores.csv（40 个学生成绩）来练，表小、看得清。

题目
1. 读进来，看前 5 行、看形状、看每列的类型。
2. 取"数学"这一列，取"姓名+数学"两列。
3. 用 loc 和 iloc 分别取出第 3 行。
4. 筛出数学 ≥ 90 的学生，再筛出"数学≥90 且英语<70"的学生。
5. 按 python_score 降序排，看前 3 名。
6. 新增一列 total（三科总分），再新增一列 avg。
7. 看班级分布、性别分布。
"""

import pandas as pd
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 20)
pd.set_option("display.unicode.east_asian_width", True)

# ============================================================ 1. 读数据
print("=" * 60)
print("1. read_csv：把表格读成 DataFrame")

df = pd.read_csv(DATA / "students_scores.csv")
print(df.head())            # 前 5 行；df.tail() 是后 5 行
print("\n形状（行, 列）：", df.shape)
print("\n列名：", list(df.columns))
print("\n每列类型：\n", df.dtypes)
print("\n整体概况 info()：")
df.info()                   # 非空数量 + 类型 + 内存占用，一张表体检必看

print("\n数值列的统计摘要 describe()：")
print(df.describe().round(2))

# ============================================================ 2. 取列
print("\n" + "=" * 60)
print("2. 取列：df['列名']")

math = df["math"]           # 取一列 → Series
print("math 这一列的前 5 个值：")
print(math.head())
print("它其实是个 Series，shape =", math.shape)

subset = df[["name", "math", "python_score"]]   # 取多列要写"列表"，两层中括号
print("\n取两列以上：")
print(subset.head(3))

# ============================================================ 3. 取行
print("\n" + "=" * 60)
print("3. 取行：loc（按标签） vs iloc（按位置）")

print("loc[3]（索引标签为 3 的那行）：")
print(df.loc[3])
print("\niloc[3]（第 4 行，从 0 数）：")
print(df.iloc[3])
print("\n注意：本数据索引刚好等于行号，所以两者结果一样；读入时若跳过行或排序过，就会不一样。")

print("\n取第 2 行到第 4 行的 name 和 math：")
print(df.loc[2:4, ["name", "math"]])
print("\n取前 3 行的第 0、4 列：")
print(df.iloc[:3, [0, 4]])

# ============================================================ 4. 筛选
print("\n" + "=" * 60)
print("4. 条件筛选：和 NumPy 布尔索引一个思路")

high_math = df[df["math"] >= 90]
print(f"数学 ≥ 90 的学生：{len(high_math)} 人")
print(high_math[["name", "class", "math"]])

both = df[(df["math"] >= 90) & (df["english"] < 70)]
print(f"\n数学 ≥ 90 且英语 < 70：{len(both)} 人")
print(both[["name", "math", "english"]])

in_class = df[df["class"].isin(["A", "B"])]
print(f"\n只要 A、B 班：{len(in_class)} 人")
print(in_class.head(3))

# 反向筛选：取反用 ~
not_a = df[~(df["class"] == "A")]
print(f"非 A 班：{len(not_a)} 人")

# ============================================================ 5. 排序
print("\n" + "=" * 60)
print("5. 排序：sort_values")

top3 = df.sort_values("python_score", ascending=False).head(3)
print("Python 成绩前 3 名：")
print(top3[["name", "class", "python_score"]])

# 多列排序：先按班级升序，再按数学降序
multi = df.sort_values(["class", "math"], ascending=[True, False])
print("\n先按班级、再按数学降序：")
print(multi[["name", "class", "math"]].head(6))

# ============================================================ 6. 新增列
print("\n" + "=" * 60)
print("6. 新增/修改列：直接赋值就行")

df["total"] = df["math"] + df["english"] + df["python_score"]
df["avg"] = (df["total"] / 3).round(1)
print(df[["name", "total", "avg"]].head())

# 按条件给新列打标签
df["level"] = "普通"
df.loc[df["avg"] >= 85, "level"] = "优秀"
df.loc[df["avg"] < 60, "level"] = "不及格"
print("\n等级分布：")
print(df["level"].value_counts())

# ============================================================ 7. 计数与分布
print("\n" + "=" * 60)
print("7. 计数：value_counts / unique / nunique")

print("班级人数：")
print(df["class"].value_counts())
print("\n性别人数（加 normalize=True 出百分比）：")
print(df["gender"].value_counts(normalize=True).round(3))
print("\n一共几个班：", df["class"].nunique(), "| 班级有哪些：", df["class"].unique())

# ============================================================ 8. 常用统计
print("\n" + "=" * 60)
print("8. 单列统计：均值、中位数、分位数")

print(f"数学平均分   : {df['math'].mean():.1f}")
print(f"数学中位数   : {df['math'].median():.1f}")
print(f"数学最高/最低: {df['math'].max()} / {df['math'].min()}")
print(f"数学 25%/75% : {df['math'].quantile(0.25):.0f} / {df['math'].quantile(0.75):.0f}")
print("\n三科之间的相关系数（谁和谁一起涨）：")
print(df[["math", "english", "python_score"]].corr().round(2))

# ============================================================ 9. 导出
print("\n" + "=" * 60)
print("9. 存回 CSV")

out = DATA / "students_with_avg.csv"
df.to_csv(out, index=False, encoding="utf-8-sig")
print("已保存：", out.name)
print("参数 index=False 表示不要存行号；encoding='utf-8-sig' 让 Excel 打开不乱码。")

"""
讲解

1) 读入那一刻就要做的三件事
   df.head()      看长什么样
   df.shape       多大规模
   df.info()      类型对不对、有没有空值
   这三步不做，后面所有计算都可能建在错的类型上（比如分数被读成文本）。

2) loc 和 iloc 的区别（最容易混）
   loc  → 按索引的"标签"取，df.loc[3] 是标签为 3 的行
   iloc → 按"位置"取，df.iloc[3] 是第 4 行
   改过索引、排过序、筛过数据之后，标签和位置就分家了。
   取列时省略行：df.loc[:, "math"]，df.iloc[:, 4]

3) 筛选语法的坑
   正确：df[df["math"] >= 90]
   错误：df["math" >= 90]  ← 少了中括号，会报错
   多条件：df[(df["math"] >= 90) & (df["english"] < 70)]
   and 不能用（会报 Truth value is ambiguous），必须 & / | / ~

4) SettingWithCopyWarning
   如果先 df2 = df[df["math"] >= 90]，再 df2["x"] = 1，pandas 会警告。
   因为 df2 可能是"视图"而不是副本。解决办法：筛选后就 .copy()。

5) 本课的业务发现
   数学和 Python 成绩相关系数明显为正 → 说明这俩能力有共同底层（逻辑/抽象）。
   如果你在真实公司做这件事，下一步就该追问"是不是同一批学生选了同一位老师"。

小挑战
1. 用 describe() 看 attendance，它的 25% 分位数是多少？说明什么？
2. 筛出 attendance < 0.7 且 avg >= 80 的学生 —— 这类人有什么特点？
3. 给 df 加一列 rank_math，用 df["math"].rank(ascending=False) 得到数学排名。
4. 用 df.groupby("class")["math"].mean() 试一下（第 4 课会正式讲），看哪个班数学最好。
5. 把 df 按班级拆开，分别存成 class_A.csv、class_B.csv、class_C.csv（提示：for 循环 + df[df["class"]==c]）。
"""
