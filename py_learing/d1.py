"""
d1.py — 数据分析从零开始（假设你已有 Python 基础）

第 2 课：读取 CSV，并快速检查数据

CSV 是常见的表格文件格式。pandas 可以读取 CSV，并把它变成 DataFrame。
本课学习 read_csv、head、columns、shape、info 和 isna。

题目
运行本课代码后，使用 pandas 检查同学成绩数据：
1. 看前 5 行数据。
2. 查看所有列名，以及数据有几行几列。
3. 检查每列有多少个空值。
4. 观察 score 列的数据类型。

提示：本脚本会在当前文件旁生成 students.csv，然后再读取它。
"""

from pathlib import Path
import pandas as pd

# 准备一份示例 CSV 数据，便于你直接运行本课
csv_path = Path(__file__).with_name("students.csv")

sample_data = [
    {"name": "小林", "class": "A", "score": 72},
    {"name": "小周", "class": "A", "score": 85},
    {"name": "小陈", "class": "B", "score": 90},
    {"name": "小吴", "class": "B", "score": 68},
    {"name": "小郑", "class": "A", "score": 95},
]
pd.DataFrame(sample_data).to_csv(csv_path, index=False, encoding="utf-8-sig")

# 练习区：从 CSV 文件读取数据
students = pd.read_csv(csv_path)

# 1. 查看前 5 行。head() 默认显示前 5 行
print("前 5 行：")
print(students.head())

# 2. 查看列名和表格形状（行数、列数）
print("\n列名：")
print(students.columns)
print("\n行数、列数：")
print(students.shape)

# 3. 检查每列空值数量。isna() 标记空值，sum() 统计数量
print("\n每列空值数量：")
print(students.isna().sum())

# 4. 查看列的数据类型和非空数量
print("\n数据概况：")
students.info()

"""
讲解

- pd.read_csv(路径)：读取 CSV 文件并返回 DataFrame。
- head()：快速预览前几行；例如 head(3) 查看前三行。
- columns：查看列名，方便确认字段是否读对。
- shape：结果为 (行数, 列数)。
- isna().sum()：统计每列缺失值（空值）的数量。
- info()：汇总每列非空数量和数据类型。score 通常会显示为 int64，代表整数。

数据分析为什么先检查数据？
真实文件可能有列名不一致、空值或类型错误。先检查，才能决定后续怎么清理和计算。

小挑战
1. 把 head() 改成 head(2)，观察输出变化。
2. 在 sample_data 中添加一行，把 score 设为 None，再运行，看看空值统计和 score 类型有什么变化。
3. 把 csv_path 改成你自己的 CSV 文件路径，读取自己的数据。例如：
   students = pd.read_csv(r"C:\\数据\\成绩.csv")

下一课：按条件筛选和排序，回答更具体的数据问题。
"""
