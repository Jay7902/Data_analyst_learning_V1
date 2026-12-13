# 数据分析学习路线（Python 版）

> 目标：5 节课打完 NumPy / pandas / Matplotlib 三根桩，然后一起做一个能写进简历的项目。
> 你的位置：Python 基础语法过关（会循环、函数、tqdm），数据分析零基础。

---

## 0. 环境：不用装任何东西

你机器上的 Python 3.10 已经装好了全部需要的库：

| 库 | 版本 | 用途 |
|---|---|---|
| numpy | 1.26.4 | 数值计算地基 |
| pandas | 2.1.3 | 表格处理主力 |
| matplotlib | 3.7.1 | 画图 |
| seaborn | 0.13.2 | 画图（更好看） |
| openpyxl | 3.1.2 | 读写 Excel |

**解释器路径**（PyCharm 里绑定这个，Settings → Project → Python Interpreter）：

```
C:\Users\等天黑\AppData\Local\Programs\Python\Python310\python.exe
```

命令行验证一行：

```powershell
& "C:\Users\等天黑\AppData\Local\Programs\Python\Python310\python.exe" -c "import pandas; print(pandas.__version__)"
```

---

## 1. 目录结构

```
Python_learning\data_analysis\
├── README.md              ← 你正在读的这个
├── data\                  ← 全部练习数据（6 个 CSV）
│   └── data_dictionary.md ← 数据字典，每列是什么意思、哪里是脏的
├── lessons\               ← 5 节课，每节一个可直接运行的 .py
│   ├── l1_numpy.py
│   ├── l2_pandas.py
│   ├── l3_cleaning.py
│   ├── l4_groupby_merge.py
│   └── l5_visualization.py
├── output\                ← 第 5 课生成的 7 张图
├── project\               ← 简历项目
│   ├── README.md          ← 项目章程：做什么、怎么做、怎么验收
│   ├── step1_inspect.py   ← 阶段 1 已完成，可直接跑
│   └── analysis.py        ← 阶段 2~5 的骨架，我们一起填
└── tools\make_data.py     ← 造数据的脚本，别改
```

---

## 2. 五节课怎么上

**每节课的固定节奏**：先读文件顶部的"题目" → 运行一遍看输出 → 对照底部"讲解" → 做"小挑战"。

| 课 | 文件 | 学完你会 | 时长 |
|---|---|---|---|
| 1 | `l1_numpy.py` | 数组、批量运算、布尔筛选、相关系数。理解"为什么不写 for 循环" | 60 min |
| 2 | `l2_pandas.py` | 读表、取列取行、条件筛选、排序、加列、计数分布 | 90 min |
| 3 | `l3_cleaning.py` | 去重、清字符串、修类型、补缺失、处理异常值 —— **决定专业度的一课** | 90 min |
| 4 | `l4_groupby_merge.py` | 分组汇总、多表合并、时间维度、透视表 —— **真正开始"分析"** | 120 min |
| 5 | `l5_visualization.py` | 6 种图 + 配色 + 中文 + 导图，一套报告级图表 | 120 min |

一周能过完。**第 3 课别跳**，它是最像"工作日常"的一课，也是最容易在面试里被问住的一课。

---

## 3. 学习时的三条硬规矩

1. **运行前先猜输出**。看到题目先在心里说出答案，再运行。猜错的地方就是你真正要学的地方。
2. **每节课至少改 3 个地方再跑**。改数字、改列名、改阈值。看懂 ≠ 会写，改过才叫会写。
3. **遇到报错先读最后一行**。Python 的报错最后一行是病名，倒数第二段是病灶位置。把报错原文复制给我，我逐行拆给你看。

---

## 4. 然后：简历项目

5 节课上完（或者上到第 4 课）就可以开工了。项目是：

> **会员制电商 2024 年度经营分析与用户分层（RFM）**

章程在 `project\README.md`，分 5 个阶段：

| 阶段 | 内容 | 谁做 |
|---|---|---|
| M1 | 数据体检 + 清洗，产出干净宽表 | 代码我写好了（`step1_inspect.py`），你负责跑通并看懂 |
| M2 | 核心指标体系：GMV / 客单价 / 复购率 / 转化率，按月·渠道·品类 | 你写，我改 |
| M3 | RFM 用户分层：8 类客户、每类规模与价值 | 你写，我改 |
| M4 | 商品与流量：ABC 分类、帕累托、UV→GMV | 你写，我改 |
| M5 | 结论页：3 条洞察 + 3 条建议 + 一页图 + 局限说明 | 一起写 |

三个人的活一个人干完了不叫项目，叫作业。**M2~M5 是你先写、我改**，这样面试时你能答得上每一个数字怎么来的。

---

## 5. 现在开始

打开 `lessons\l1_numpy.py`，从上往下读，然后运行它。
