# Python 数据分析 · 学习与实战记录

> 一份从零基础到大一统练习的数据分析成长记录：**11 个 Jupyter 练习 + 2 个独立数据清洗案例 + 1 个电商经营分析项目**。
> 目标岗位：**数据分析师**。所有代码均可运行，所有数据口径均有出处。

---

## 一、这个仓库是什么


- **基础三件套**：NumPy → Pandas → Matplotlib，每块都有独立练习笔记；
- **数据清洗**：两个真实结构的问题数据集，从脏表清洗到可直接分析的结果表；
- **分析项目**：一份 4200 笔订单的模拟电商数据，按"数据体检 → 指标体系 → 用户分层 → 商品流量 → 结论"五阶段推进。

**数据均为公开数据集或脚本模拟生成，不含任何真实公司业务数据。**

---

## 二、目录结构

```
Python_learning/
├── Data_Analyst_learning_Project/     # 我的练习主体
│   ├── Numpy/                         # NumPy 四篇笔记
│   ├── Pandas/                        # Pandas 两篇笔记
│   ├── Matplotlib/
│   │   ├── plt_practice1/             # 基础绘图练习
│   │   └── weather_for_plt/           # 3×3 九宫格进阶练习 + 成图
│   └── data_analysis/
│       ├── student_clean/             # 学生成绩脏数据清洗及结果
│       └── Titanic_clean/             # 泰坦尼克数据清洗及结果
├── titanic/                           # Kaggle 原始数据
├── data_analysis_From_Codex/          # Codex生成的教学脚本与分析骨架
│   ├── lessons/                       # 五节课教学脚本 l1~l5
│   ├── project/                       # 电商分析项目（骨架）
│   ├── tools/                         # 模拟数据生成器
│   ├── data/                          # 练习数据与数据字典
│   └── output/                        # 运行产物（图表、清洗表）
├── Excel练习.xlsx                      # Excel 函数与透视表练习
└── README.md
```

---

## 三、代码来源说明

这个仓库里的内容**分两类来源**，
下面逐目录标注，用于判断哪些是我写的、哪些是 AI 辅助生成的。

### 由我编写

| 路径 | 内容 | 说明 |
|---|---|---|
| `Data_Analyst_learning_Project/Numpy/*.ipynb` | NumPy 四天笔记 | 数组创建、`ndarray` 运算与广播、数学/比较/排序函数 |
| `Data_Analyst_learning_Project/Pandas/*.ipynb` | Pandas 两天笔记 | `Series` 与 `DataFrame` 的索引、筛选、增列、排序 |
| `.../Matplotlib/plt_practice1/Matplotlib_1.ipynb` | 基础绘图练习 | 折线、柱状、散点、直方图与中文显示 |
| `.../Matplotlib/weather_for_plt/plt_weather.ipynb` | 九宫格进阶练习 | 3×3 组合图，产出「各城市天气参数统计图」 |
| `.../data_analysis/student_clean/data_clean_student.ipynb` | 学生成绩清洗 | 去重、字符串清洗、分数类型转换、异常值处理、描述性统计 |
| `.../data_analysis/Titanic_clean/data_clean_titanic.ipynb` | 泰坦尼克清洗 | 缺失值填充、姓名拆分、无用列剔除、结果落盘 |
| `titanic/titanic_clean.csv` | 清洗结果 | 上述 notebook 的输出 |
| `Excel练习.xlsx` | Excel 练习 | 常用函数、数据透视表 |

### 由 Codex（AI 编程助手）生成

| 路径 | 内容 | 我做了什么 |
|---|---|---|
| `data_analysis_From_Codex/README.md` | 五节课学习路线说明 | 按路线逐课学习并完成练习 |
| `data_analysis_From_Codex/lessons/l1~l5*.py` | NumPy / Pandas / 清洗 / 分组 / 可视化五节课脚本 | 逐节运行、改参数、验证理解 |
| `data_analysis_From_Codex/tools/make_data.py` | 模拟电商数据生成器（4200 订单 / 800 客户 / 30 SKU） | 仅运行，未改动 |
| `data_analysis_From_Codex/project/README.md` | 项目章程：五阶段任务与验收标准 | 作为实施依据 |
| `data_analysis_From_Codex/project/step1_inspect.py` | M1 数据体检与清洗脚本 | 跑通、核对行数与 GMV 口径 |
| `data_analysis_From_Codex/project/analysis_1.py` | M2~M5 骨架（带验收标准与 TODO） | 我正在按骨架实现 |
| `data_analysis_From_Codex/data/*.csv`、`data_dictionary.md` | 练习数据与字段口径字典 | 阅读并使用 |
| `Data_Analyst_learning_Project/data_for_learning/*` | 同上数据的副本 | 用于清洗练习 |
| `.../Matplotlib/weather_for_plt/generate_weather_data.py`、`README.md` | 模拟天气数据与说明 | 用其数据完成绘图练习 |
| `data_analysis_From_Codex/output/*` | 脚本运行产物（图表、`clean_orders.csv`、数据体检报告） | 运行生成 |

### 关于 AI 辅助的说明

我把 AI 用在三件事上：**搭建教学脚手架、生成模拟数据、审阅我的代码**。核心的数据清洗逻辑、图表配置和逐步实现都是我自己动手写的——这也是我在面试中愿意主动说明的部分：会用工具，也能判断工具给的东西对不对。

---

## 四、能力与证据对照

| 面试常考能力 | 我的证据 | 具体体现 |
|---|---|---|
| 数据读取与结构探查 | 两个清洗 notebook | `shape` / `dtypes` / `isnull().sum()` / `duplicated()` 的固定体检流程 |
| 缺失值处理 | Titanic 清洗 | 按分布选择均值填充 `Age`，并理解均值/中位数的取舍 |
| 脏字符串清洗 | 学生成绩清洗 | `str.strip()` 统一大小写、`replace("分","")`、`to_numeric(errors="coerce")` |
| 去重与主键约束 | 学生成绩清洗 | `drop_duplicates(subset=["student_id"], keep="first")` |
| 特征派生 | Titanic 清洗 | 从 `Name` 拆分姓氏与称谓、剔除 `Ticket` / `Cabin` 等低信息列 |
| 探索性统计 | 学生成绩清洗 | `describe()` 转置输出可直接进报告的统计表 |
| 可视化表达 | Matplotlib 两个 notebook | 单图与 3×3 组合图，含中文标签与导出 |
| 指标体系 | 电商项目 M1 | GMV 口径（仅"已完成"订单）、订单数、有效客户数 |
| 业务分析框架 | 电商项目章程 | 月度/渠道/品类三维度、RFM 八分层、ABC 与帕累托 |

---

## 五、可以展开讲的分析案例

### 案例 ：会员制电商年度经营分析

- **数据规模**：4200 笔订单、800 名会员、30 个 SKU、366 天流量；
- **五阶段**：M1 数据体检与清洗 → M2 核心指标体系 → M3 RFM 用户分层 → M4 商品与流量 → M5 结论页；
- **当前进度**：**M1 已完成**（清洗后有效订单与 GMV 可复现），M2~M5 正按 `analysis_1.py` 中的验收标准逐段实现；
- **已定口径**：GMV 只计"已完成"订单；客单价分母只用有效单；RFM 快照日 2024-12-31。

---

## 六、运行环境

| 项 | 值 |
|---|---|
| Python | 3.10 |
| 核心库 | numpy 1.26.4 / pandas 2.1.3 / matplotlib 3.7.1 |
| 辅助库 | seaborn 0.13.2 / openpyxl 3.1.2 |
| IDE | PyCharm |

命令行验证：

```bash
python -c "import pandas, numpy, matplotlib; print(pandas.__version__, numpy.__version__)"
```

> 注意：部分 notebook 内的读取路径为绝对路径，迁移到其他机器时需先改路径，或统一改为相对路径。

---

## 七、局限与下一步

- **数据是模拟的**：电商与天气数据由脚本按业务逻辑生成，不代表真实市场；结论用于验证方法，不用于指导决策。
- **项目未完结**：M2~M5 尚未全部完成，README 会随进度更新，不做提前完成度的包装。
- **下一步计划**：补齐 RFM 分层与流量漏斗 → 输出一页分析结论 → 把硬编码路径统一为相对路径 → 补充单元测试校验口径。

---

## 八、三句话自我介绍（可直接用于面试开口）

1. 我用 11 个 Jupyter 练习建立了 NumPy、Pandas、Matplotlib 的完整操作链路，并独立完成了两个数据清洗案例。
2. 我正在把一个 4200 笔订单的电商数据集做成完整的年度经营分析，从 GMV 口径定义做到用户分层，每一步都有验收标准。
3. 我把 AI 当脚手架和代码审查工具用，但每个结论的来龙去脉我都能自己讲清楚。
