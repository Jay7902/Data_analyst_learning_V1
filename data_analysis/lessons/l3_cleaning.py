"""
l3_cleaning.py —— 数据分析第 3 课：脏数据清洗（决定你专业度的环节）

真实数据从来不干净。这一课用 data/students_scores_dirty.csv（我故意做脏的版本），
练 5 件事：去重、去空格、改类型、补空值、处理异常值。

这份脏数据里埋了 6 类问题，你跑起来会一层层看到：
  ① 重复行  ② 班级写法不统一（a / " B" / "C " / 空）  ③ 分数混进"分"字变成文本
  ④ 姓名前后有空格、有空的姓名  ⑤ 三列分数有缺失  ⑥ attendance 有 12.0 和 -0.1 这种离谱值

题目
1. 先体检：几行几列、每列空几个、类型是什么、有没有重复。
2. 去重。
3. 清字符串：姓名去空格、班级统一成大写无空格。
4. 把 python_score 从"85分"还原成数字 85。
5. 处理缺失值：按班级中位数补分数，姓名空的直接删。
6. 处理异常值：attendance 必须在 0~1，超出的置空再补齐中位数。
7. 存成 data/students_clean.csv，并输出一份"清洗前后对比"。
"""

import pandas as pd
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
pd.set_option("display.width", 160)
pd.set_option("display.unicode.east_asian_width", True)

# ============================================================ 1. 先体检
print("=" * 60)
print("1. 体检：不清洗之前，先知道脏在哪")

dirty = pd.read_csv(DATA / "students_scores_dirty.csv")
print("形状：", dirty.shape)
print("\n每列空值数量：")
print(dirty.isna().sum())
print("\n每列类型：")
print(dirty.dtypes)
print("\n完全重复的行数：", dirty.duplicated().sum())
print("班级取值（注意大小写和空格）：", dirty["class"].unique())
print("\npython_score 长什么样（它被'分'字污染了）：")
print(dirty["python_score"].head(8).tolist())

rows_before = len(dirty)
df = dirty.copy()          # 永远在副本上改，保留原始数据

# ============================================================ 2. 去重
print("\n" + "=" * 60)
print("2. 去重：drop_duplicates")

print(f"去重前 {len(df)} 行")
df = df.drop_duplicates()
print(f"去重后 {len(df)} 行（删掉 {rows_before - len(df)} 行）")

# 如果只按某几列判断重复（比如同一个 student_id 只留一条）：
# df = df.drop_duplicates(subset=["student_id"], keep="first")

# ============================================================ 3. 字符串清洗
print("\n" + "=" * 60)
print("3. 字符串清洗：str.strip / str.upper / str.replace")

# 班级：去空格 + 统一大写
df["class"] = df["class"].str.strip().str.upper()      # " a" → "A"，"C " → "C"
df["class"] = df["class"].fillna("未知")                # 类别列的空值单独标出来，别让它污染分组
print("班级清洗后：", df["class"].unique())

# 姓名：去掉前后空格
df["name"] = df["name"].str.strip()
print("姓名清洗后前 6 个：", df["name"].head(6).tolist())

# 分数：把"分"字去掉，再转成数字
df["python_score"] = df["python_score"].astype(str).str.replace("分", "", regex=False)
df["python_score"] = pd.to_numeric(df["python_score"], errors="coerce")
print("python_score 清洗后类型：", df["python_score"].dtype)

# 这一步为什么关键：类型是 object 时，mean() 会直接报错或者算出诡异结果
# 用 pd.to_numeric(errors="coerce") 的好处：转不动的变成 NaN，不会整句崩掉

# ============================================================ 4. 处理缺失值
print("\n" + "=" * 60)
print("4. 缺失值：dropna（删） vs fillna（补）")

print("当前空值：")
print(df.isna().sum())

# (1) 姓名都空的行没意义，删掉
df = df.dropna(subset=["name"])
print(f"\n删掉空姓名后：{len(df)} 行")

# (2) 分数空值用"同班同学的中位数"补 —— 比用全局均值更合理
for col in ["math", "english", "python_score"]:
    df[col] = df[col].fillna(df.groupby("class")[col].transform("median"))
    df[col] = df[col].fillna(df[col].median())     # 保险：万一某个班整列都空，再用全局中位数兜底

print("\n补完之后还剩空值：")
print(df.isna().sum())

# 补法的选择逻辑：
#   缺失少且随机 → 用中位数补（对极端值不敏感）
#   缺失很多    → 考虑删列，或造一个"未知"分类
#   有明显分组  → 按组内中位数补（就是上面这招）

# ============================================================ 5. 异常值
print("\n" + "=" * 60)
print("5. 异常值：先看分布，再按业务规则截")

print("attendance 的描述统计：")
print(df["attendance"].describe().round(2))

# 业务常识：出勤率只能在 0~1 之间，超出的肯定是填错了
df.loc[~df["attendance"].between(0, 1), "attendance"] = pd.NA
print(f"\n非法 attendance 有 {df['attendance'].isna().sum()} 个，已置空")

df["attendance"] = df["attendance"].fillna(df["attendance"].median())
print("用中位数补完后：")
print(df["attendance"].describe().round(2))

# 另一种通用方法：IQR 法则（不管业务规则时用）
# Q1, Q3 = df["math"].quantile([0.25, 0.75])
# IQR = Q3 - Q1
# df[(df["math"] < Q1-1.5*IQR) | (df["math"] > Q3+1.5*IQR)]

# ============================================================ 6. 收尾
print("\n" + "=" * 60)
print("6. 收尾：改类型、重置索引、存盘")

df["math"] = df["math"].astype(int)
df["english"] = df["english"].astype(int)
df["python_score"] = df["python_score"].astype(int)
df["attendance"] = df["attendance"].round(2)
df = df.sort_values("student_id").reset_index(drop=True)

print("最终形状：", df.shape)
print("最终类型：\n", df.dtypes)

out = DATA / "students_clean.csv"
df.to_csv(out, index=False, encoding="utf-8-sig")
print("\n已保存：", out.name)

print("\n清洗前后对比：")
print(f"  行数      {rows_before} → {len(df)}")
print(f"  重复行    {dirty.duplicated().sum()} → {df.duplicated().sum()}")
print(f"  空值合计  {dirty.isna().sum().sum()} → {df.isna().sum().sum()}")
print(f"  班级写法  {len(dirty['class'].unique())} 种 → {df.loc[df['class'] != '未知', 'class'].nunique()} 个班"
      f"（另有 {(df['class'] == '未知').sum()} 条无法推断，用'未知'占位）")

"""
讲解

1) 清洗的固定顺序（背下来）
   体检 → 去重 → 统一文本格式 → 修类型 → 处理缺失 → 处理异常 → 存盘
   顺序不能乱：先修类型，否则后面算中位数会失败；先去除重，否则重复行会污染中位数。

2) 四个高频函数
   str.strip()       去首尾空格（脏数据里最高频的问题，肉眼看不见）
   str.upper()       统一大小写
   str.replace()     替换字符串
   pd.to_numeric(errors="coerce")  强转数字，转不动的给 NaN

3) 缺失值到底补不补
   能不补就不补 —— 补齐等于虚构数据，会稀释真实信号。
   必须补时才补，而且补法要说得出口："用同班中位数补，因为班级间难度不同"。
   面试时被问"你怎么处理缺失值"，答"看业务含义 + 看缺失比例 + 说清补法理由"，就够了。

4) 异常值不要一删了之
   先问：是录入错误（12.0 的出勤率）、还是真实极端事件（大促当天销量翻 5 倍）？
   前者清洗，后者保留 —— 第 5 课你会看到，删掉大促日反而会看错整年的趋势。

5) 为什么每次都先 .copy()
   直接改读到内存的 df 虽然也行，但你之后要对比"清洗前 vs 清洗后"，
   原始数据留一份，report 才写得出数字。

小挑战
1. 把"按班级中位数补分数"改成"按性别中位数补"，结果会差多少？值得换吗？
2. 用 IQR 法则找出 math 的异常值，看有几个。
3. 给 df 加一列 data_quality，标记每行是"补过值"还是"原始值"（提示：在补之前先记下 isna()）。
4. 试着把 attendance 改成百分比（88% 这种字符串），再体会一次 pd.to_numeric 的必要性。
"""
