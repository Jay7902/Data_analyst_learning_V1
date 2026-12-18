# 🛒 线上商城年度经营数据分析

> 基于一家会员制线上商城 2024 年全年订单、商品、客户与站点流量数据，完成 **数据清洗 → 指标体系搭建 → 客户价值分层（RFM）→ 品类 ABC 分类 → 流量转化分析** 的端到端分析，并输出可复用的明细表与 KPI 结果表。

`Python 3` · `pandas` · `Jupyter Notebook` · `CSV`

---

## 📌 项目概览

| 项目 | 说明 |
|---|---|
| 分析对象 | 会员制线上商城（6 大品类、30 个 SKU、4 个销售渠道） |
| 分析周期 | 2024-01-01 ~ 2024-12-31 |
| 数据规模 | 4,200 笔订单、800 名注册客户、30 个商品、366 天流量记录 |
| 有效样本 | 已完成订单 3,593 笔，覆盖 652 名有成交客户 |
| 数据说明 | 数据集为模拟生成的业务数据（固定随机种子，可复现） |

---

## 📦 分析成果与保存位置

每个分析环节的结果都会单独落盘成 CSV，**保存在对应主题的子目录下**（均由 `Analysis_mall.ipynb` 直接导出，`utf-8-sig` 编码，Excel 可直接打开）：

| 分析环节 | 结果文件（相对本目录） | 文件内容 |
|---|---|---|
| 数据清洗 | `mall_data_clean/data_clean.csv` | 已完成订单明细 + 商品维度（3,593 行 × 15 列） |
| 经营 KPI · 月度 | `kpi/month_kpi.csv` | 月度 GMV、订单数、客单价、PV/UV、GMV 环比增长量与增长率 |
| 经营 KPI · 渠道 | `kpi/channel_kpi.csv` | 各渠道 GMV、订单数、客单价、平台复购数 |
| 经营 KPI · 品类 | `kpi/category_kpi.csv` | 各品类 GMV、订单数、客单价、毛利空间 |
| 客户价值 · RFM | `RFM/customer_RFM.csv` | RFM 完整明细（含 last_order_date、频次、金额、R/F/M 档位） |
| 客户价值 · 打分 | `RFM/customer_RFM_clear.csv` | 精简打分表（customer_id、R、F、M） |
| 客户价值 · 消费分层 | `ABC_Classify/classify_by_customer.csv` | 每位客户消费金额、占年度 GMV 比例、A/B/C/D 层级 |
| 品类 ABC 分类 | `ABC_Classify/classify_by_category.csv` | 各品类年度 GMV、占比、ABC 分类 |
| 流量转化分析 | `conversion_rate/monthly_conversion_rate.csv` | 月度 PV、UV、下单数、GMV、月度转化率 |

---

## ✨ 核心结论速览

- **全年 GMV 146.24 万元**（已完成订单口径），共 3,593 单，客单价 **407.01 元**。
- **大促驱动明显**：11 月 GMV 37.11 万（环比 **+347.79%**），6 月 26.34 万（环比 **+170.22%**），两个月合计贡献全年约 **43.4%** 的 GMV。
- **渠道结构**：天猫贡献 36.1% GMV 为第一大盘，京东 26.4%、抖音 25.0%、私域 12.6%；**私域客单价最高（419.26 元）**，但订单量最少。
- **品类集中度高**：数码 + 服饰两个品类合计占 **61.3%** GMV，被划为 A 类；图书、食品合计不足 10%，为 C 类。
- **客户价值高度倾斜**：按消费占比分层，**A 类 25% 的客户贡献了 69.64% 的 GMV**，头部效应显著。
- **转化率稳定在 2.5% 左右**：流量口径全年下单/UV ≈ **2.54%**，6 月（2.73%）与 11 月（2.61%）为转化高峰，与大促节奏一致。

---

## 🧱 数据集

| 文件 | 粒度 | 行数 | 关键字段 |
|---|---|---:|---|
| `mall_data/mall_orders.csv` | 订单行（事实表） | 4,200 | order_id、order_date、customer_id、product_id、quantity、unit_price、discount_rate、channel、status |
| `mall_data/mall_products.csv` | 商品 | 30 | product_id、product_name、category、cost、list_price |
| `mall_data/mall_customers.csv` | 客户 | 800 | customer_id、register_date、city、age、gender、member_level |
| `mall_data/web_traffic.csv` | 天 | 366 | date、pv、uv、orders、gmv |
| `mall_data/data_dictionary.md` | — | — | 字段口径与业务设定说明 |

数据中已埋设的真实业务问题：`discount_rate` 有 180 个空值（空值 = 未打折，填 0）、`order_date` 为字符串需转日期、订单状态含「已完成 / 已退货 / 待付款」需按口径过滤、流量表与订单表为两套快照不可混用。

---

## 🔄 分析流程

```mermaid
flowchart LR
    A["原始数据<br/>orders / products<br/>customers / traffic"] --> B["数据清洗<br/>缺失值填充 · 类型转换<br/>状态过滤 · 表关联"]
    B --> C["data_clean.csv<br/>3,593 条已完成订单"]
    C --> D["经营 KPI<br/>月度 / 渠道 / 品类"]
    C --> E["客户价值分析<br/>RFM 打分 + 消费分层"]
    C --> F["品类 ABC 分类<br/>帕累托验证"]
    A --> G["流量转化分析<br/>月度下单/UV"]
    D --> D1["month_kpi · channel_kpi · category_kpi"]
    E --> E1["customer_RFM · classify_by_customer"]
    F --> F1["classify_by_category"]
    G --> G1["monthly_conversion_rate"]
```

---

## 📈 分析模块与结果

### 1. 数据清洗

- `discount_rate` 缺失值按「未打折」填充为 0；
- `order_date`、`date` 统一转为 `datetime` 类型；
- 仅保留 `status == "已完成"` 的订单参与经营分析，剔除退货与未付款；
- 订单表左连接商品表，补充品类与成本信息，派生 `amount`（成交金额）与 `profit`（毛利空间）。

> 📄 **保存结果：** `mall_data_clean/data_clean.csv`（3,593 行 × 15 列，清洗后的已完成订单明细）

### 2. 经营 KPI

> 📄 **保存结果：** `kpi/month_kpi.csv`（月度）、`kpi/channel_kpi.csv`（渠道）、`kpi/category_kpi.csv`（品类）

**月度表现**（见 `kpi/month_kpi.csv`，下表为节选）

| 月份 | GMV（元） | 订单数 | 客单价（元） | GMV 环比 |
|---|---:|---:|---:|---:|
| 2024-06 | 263,381 | 616 | 427.57 | +170.22% |
| 2024-11 | 371,050 | 920 | 403.32 | +347.79% |
| 2024-12 | 79,238 | 200 | 396.19 | −78.64% |

**渠道表现**（`kpi/channel_kpi.csv`）

| 渠道 | GMV（元） | GMV 占比 | 订单数 | 客单价（元） |
|---|---:|---:|---:|---:|
| 天猫 | 527,475 | 36.1% | 1,296 | 407.00 |
| 京东 | 385,993 | 26.4% | 924 | 417.74 |
| 抖音 | 365,281 | 25.0% | 935 | 390.67 |
| 私域 | 183,638 | 12.6% | 438 | 419.26 |

**品类经营**（`kpi/category_kpi.csv`）—— 数字为各品类毛利空间指标（`(成交单价 − 成本) / 成本`）的均值：

| 品类 | GMV（元） | 订单数 | 客单价（元） | 毛利空间 |
|---|---:|---:|---:|---:|
| 数码 | 521,404 | 575 | 906.79 | 109.29% |
| 服饰 | 375,328 | 620 | 605.37 | 110.29% |
| 美妆 | 215,888 | 605 | 356.84 | 87.63% |
| 家居 | 207,669 | 615 | 337.67 | 89.18% |
| 图书 | 78,773 | 574 | 137.24 | 115.97% |
| 食品 | 63,325 | 604 | 104.84 | 111.70% |

### 3. 客户价值分析：RFM 与消费分层

> 📄 **保存结果：** `RFM/customer_RFM.csv`（RFM 完整明细）、`RFM/customer_RFM_clear.csv`（打分表：customer_id、R、F、M）、`ABC_Classify/classify_by_customer.csv`（消费占比分层）

**RFM 三档打分**（见 `RFM/customer_RFM.csv` 与 `RFM/customer_RFM_clear.csv`，共 652 名客户）

| 维度 | 口径 | 档位分布 |
|---|---|---|
| **R**（最近一次消费） | 距 2024-12-31 的天数：≤30 天 / 31–90 天 / >90 天 | R1 148 · R2 306 · R3 198 |
| **F**（消费频次） | 有效订单数：≤20 次 / 21–80 次 / >80 次 | F0 627 · F1 24 · F2 1 |
| **M**（消费金额） | 累计金额：≤2,000 元 / 2,001–10,000 元 / >10,000 元 | M0 440 · M1 193 · M2 19 |

**消费贡献分层**（见 `ABC_Classify/classify_by_customer.csv`，按消费占比 `qcut` 分位划分）

| 层级 | 人数 | 占比 | 客户价值定位 |
|---|---:|---:|---|
| A | 163 | 25.0% | 核心高价值客户，建议专属权益与定向维护 |
| B | 163 | 25.0% | 潜力客户，适度促活、提升复购 |
| C | 228 | 35.0% | 一般客户，常规运营触达 |
| D | 98 | 15.0% | 低贡献客户，控制营销成本 |

A 类客户合计贡献全年 GMV 的 **69.64%**，符合典型的头部集中特征。

### 4. 品类 ABC 分类

> 📄 **保存结果：** `ABC_Classify/classify_by_category.csv`

以品类 GMV 占全年 GMV 的比例划分 A（≥15%）/ B（10%–15%）/ C（<10%），结果如下：

| 分类 | 品类 | 占比 |
|---|---|---:|
| A | 数码、服饰 | 35.7%、25.7% |
| B | 美妆、家居 | 14.8%、14.2% |
| C | 图书、食品 | 5.4%、4.3% |

### 5. 流量转化分析

> 📄 **保存结果：** `conversion_rate/monthly_conversion_rate.csv`

按自然月汇总 PV / UV / 下单数，计算月度下单转化率 `orders / uv`，结果如下：

| 指标 | 数值 |
|---|---:|
| 全年 PV | 396,279 |
| 全年 UV | 174,336 |
| 全年下单数（流量口径） | 4,434 |
| 全年转化率 | ≈ 2.54% |
| 转化率前三月份 | 6 月 2.73%、11 月 2.61%、12 月 2.60% |

流量整体平稳，转化率与 GMV 高峰同步出现在 618、双 11 所在月份，说明增长主要来自「大促期间的转化提升」而非日常流量扩容。

---

## 📁 目录结构

```
Mall_data_analysis/
├── Analysis_mall.ipynb              # 全流程分析代码（清洗 → KPI → RFM → ABC → 转化率）
├── README.md                        # 项目说明
├── mall_data/                       # 原始数据与数据字典
│   ├── mall_orders.csv
│   ├── mall_customers.csv
│   ├── mall_products.csv
│   ├── web_traffic.csv
│   └── data_dictionary.md
├── mall_data_clean/
│   └── data_clean.csv               # 清洗后订单明细（已完成订单 + 商品维度）
├── kpi/
│   ├── month_kpi.csv                # 月度 GMV / 订单数 / 客单价 / 环比
│   ├── channel_kpi.csv              # 渠道 KPI
│   └── category_kpi.csv             # 品类 KPI
├── RFM/
│   ├── customer_RFM.csv             # RFM 明细（含原始 R/F/M 数值）
│   └── customer_RFM_clear.csv       # RFM 打分结果（customer_id, R, F, M）
├── ABC_Classify/
│   ├── classify_by_category.csv     # 品类 ABC 分类
│   └── classify_by_customer.csv     # 客户消费占比分层
└── conversion_rate/
    └── monthly_conversion_rate.csv  # 月度流量与转化率
```

---

## 📐 指标口径说明

| 指标 | 计算方式 |
|---|---|
| GMV | 仅统计 `status == "已完成"` 订单，`Σ quantity × unit_price` |
| 订单数 | 已完成订单的订单笔数 |
| 客单价 AOV | GMV ÷ 已完成订单数 |
| 客户数 | `customer_id` 去重计数 |
| GMV 环比增长率 | （本月 GMV − 上月 GMV）÷ 上月 GMV |
| RFM | R = 距年末最后下单天数；F = 有效订单数；M = 累计消费金额 |
| 转化率 | 流量表 `orders ÷ uv`（按月汇总） |

> 流量表与订单表为两套统计快照，GMV / 订单 KPI 取订单表，转化率取流量表，两者不交叉加总。

---

## ⚙️ 复现步骤

1. 安装依赖：`pip install pandas jupyter`
2. 打开 `Analysis_mall.ipynb`，将第 2 个代码单元中的 `Base` 改为本地 `mall_data/` 目录路径；
3. 依次运行全部单元格，结果 CSV 会覆盖写入各子目录（文件编码统一为 `utf-8-sig`，Excel 可直接打开）。

---

## 🔍 说明与后续可优化方向

- 频次 F 的档位阈值（20 / 80 次）相对当前样本偏宽，绝大多数客户集中在 F0，后续可结合复购分布重新划档；
- 当前 `amount` 按 `quantity × unit_price` 计算，`discount_rate` 已清洗为 0 但未叠加到金额中，如需更精细的实收口径可在 `amount` 中乘以 `(1 − discount_rate)`；
- 可进一步引入客户生命周期、留存率与品类交叉购买分析，补充渠道 ROI 与营销成本视角。


