# 📊 数据分析项目集 · 电商经营分析 & 城市天气可视化

> `Data_analysis` 目录下的两个端到端数据分析项目：
> ① **线上电商年度经营数据分析**（pandas 业务分析：数据清洗 → KPI 指标体系 → RFM / ABC 客户与品类分层 → 流量转化）；
> ② **城市天气数据可视化分析**（Matplotlib 3×3 九宫格：9 种图型、9 个子图，对比福州 / 上海 / 北京三城全年气候）。

`Python 3` · `pandas` · `NumPy` · `Matplotlib` · `Jupyter Notebook` · `CSV`

---

## 🗂️ 项目一览

| # | 项目 | 目录 | 数据规模 | 核心方法 | 成果文件 |
|---|---|---|---|---|---|
| 1 | 线上电商年度经营数据分析 | `Mall_data_analysis/` | 4,200 笔订单、800 名客户、30 个商品、366 天流量 | 清洗、透视聚合、环比、RFM 打分、qcut 分层、ABC 分类、转化率 | 9 个结果 CSV（明细 + KPI）+ `Analysis_mall.ipynb` |
| 2 | 城市天气数据可视化分析 | `weather_for_plt/` | 3 城 × 366 天 = 1,098 行 × 28 列 | 日期解析、按月/季聚合、`pivot_table`、9 种 Matplotlib 图型 | `各城市天气参数统计图.png`（3×3 九宫格）+ `plt_weather.ipynb` |

---

# 项目一 · 线上电商年度经营数据分析

## 项目简介

以一家会员制线上电商 2024 年全年数据为对象（6 大品类、30 个 SKU、天猫 / 京东 / 抖音 / 私域 4 个渠道），完成从原始数据清洗到经营指标、客户价值、品类结构与流量转化的完整分析，并把每一步的中间结果与 KPI 结果落盘为可复用的 CSV。

| 项目 | 说明 |
|---|---|
| 分析周期 | 2024-01-01 ~ 2024-12-31 |
| 数据规模 | 4,200 笔订单、800 名注册客户、30 个商品、366 天流量记录 |
| 有效样本 | 已完成订单 3,593 笔，覆盖 652 名有成交客户 |
| 数据说明 | 模拟生成的业务数据（固定随机种子，可复现） |

**数据集**

| 文件 | 粒度 | 行数 | 关键字段 |
|---|---|---:|---|
| `mall_data/mall_orders.csv` | 订单行（事实表） | 4,200 | order_id、order_date、customer_id、product_id、quantity、unit_price、discount_rate、channel、status |
| `mall_data/mall_products.csv` | 商品 | 30 | product_id、product_name、category、cost、list_price |
| `mall_data/mall_customers.csv` | 客户 | 800 | customer_id、register_date、city、age、gender、member_level |
| `mall_data/web_traffic.csv` | 天 | 366 | date、pv、uv、orders、gmv |
| `mall_data/data_dictionary.md` | — | — | 字段口径与业务设定 |

## 分析目标

1. 建立可信的**指标口径**（GMV、订单数、客单价、客户数），剔除退货与未付款，避免口径混用；
2. 看清**时间 × 渠道 × 品类**三个维度的经营表现，定位大促峰值与结构差异；
3. 用 **RFM + 消费贡献分层**识别高价值客户，量化头部客户的贡献；
4. 用 **ABC 分类**判断品类集中度，指导资源投入；
5. 用**流量—下单转化率**判断增长来自流量还是转化。

## 分析过程

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
    A(["📥 原始业务数据<br/>订单 · 商品<br/>客户 · 流量"])
    B("🧹 清洗与派生<br/>缺失填充<br/>类型转换<br/>状态过滤 · 表关联<br/>派生金额与毛利")
    D("📈 经营 KPI<br/>月度 · 渠道 · 品类<br/>GMV · 客单价<br/>环比增长")
    E("👥 RFM 客户分层<br/>R 最近 · F 频次<br/>M 金额 · 三档打分<br/>→ A/B/C/D 四层")
    F("📦 品类 ABC 分类<br/>按 GMV 占比分档")
    G("🔁 流量转化分析<br/>月度 PV / UV<br/>下单数 · 转化率<br/>= orders / uv")
    I(["📄 结果落盘<br/>9 份结果 CSV<br/>（明细 + KPI）"])

    A --> B
    B --> D
    B --> E
    B --> F
    A --> G
    D --> I
    E --> I
    F --> I
    G --> I

    classDef raw fill:#E0F2FE,stroke:#0EA5E9,stroke-width:1.5px,color:#0C4A6E
    classDef step fill:#F8FAFC,stroke:#94A3B8,stroke-width:1.5px,color:#1E293B
    classDef core fill:#EDE9FE,stroke:#8B5CF6,stroke-width:1.5px,color:#4C1D95
    classDef out fill:#FEF3C7,stroke:#F59E0B,stroke-width:1.5px,color:#78350F
    class A raw
    class B step
    class D,E,F,G core
    class I out
    linkStyle default stroke:#94A3B8,stroke-width:1.5px
```

## 核心结论

- **全年 GMV 146.24 万元**，共 3,593 单，客单价 **407.01 元**。
- **大促驱动明显**：11 月 GMV 37.11 万（环比 **+347.79%**），6 月 26.34 万（环比 **+170.22%**），两个月合计贡献全年约 **43.4%** 的 GMV。
- **渠道**：天猫贡献 36.1% GMV 居首，京东 26.4%、抖音 25.0%、私域 12.6%；**私域客单价最高（419.26 元）**但订单量最少。
- **品类集中**：数码（35.7%）+ 服饰（25.7%）合计占 **61.3%**，划为 A 类；美妆、家居为 B 类；图书、食品合计不足 10%，为 C 类。
- **客户价值高度倾斜**：A 类 25% 的客户（163 人）贡献了 **69.64%** 的 GMV；各层人数 A 163 / B 163 / C 228 / D 98。
- **转化率稳定在 2.5% 左右**：全年下单/UV ≈ **2.54%**，6 月（2.73%）与 11 月（2.61%）为高峰，与大促节奏一致，增长主要来自大促期间的转化提升而非流量扩容。

## 产出文件与保存位置

| 分析环节 | 结果文件（相对 `Mall_data_analysis/`） | 内容 |
|---|---|---|
| 数据清洗 | `mall_data_clean/data_clean.csv` | 已完成订单明细 + 商品维度（3,593 行 × 15 列） |
| 经营 KPI · 月度 | `kpi/month_kpi.csv` | 月度 GMV、订单数、客单价、PV/UV、环比增长量与增长率 |
| 经营 KPI · 渠道 | `kpi/channel_kpi.csv` | 各渠道 GMV、订单数、客单价、平台复购数 |
| 经营 KPI · 品类 | `kpi/category_kpi.csv` | 各品类 GMV、订单数、客单价、毛利空间 |
| 客户价值 · RFM | `RFM/customer_RFM.csv` | RFM 完整明细（含 last_order_date、频次、金额、档位） |
| 客户价值 · 打分 | `RFM/customer_RFM_clear.csv` | 精简打分表（customer_id、R、F、M） |
| 客户价值 · 分层 | `ABC_Classify/classify_by_customer.csv` | 消费金额、占年度 GMV 比例、A/B/C/D 层级 |
| 品类 ABC 分类 | `ABC_Classify/classify_by_category.csv` | 品类年度 GMV、占比、ABC 分类 |
| 流量转化分析 | `conversion_rate/monthly_conversion_rate.csv` | 月度 PV、UV、下单数、GMV、月度转化率 |

> 口径：GMV 仅统计「已完成」订单（`Σ quantity × unit_price`）；订单数按订单笔数；客户数按 `customer_id` 去重；流量表与订单表为两套快照，分别用于转化率与经营 KPI，不交叉加总。

---

# 项目二 · 城市天气数据可视化分析

## 项目简介

基于福州、上海、北京 3 座城市 2024 年全年逐日天气数据（1,098 行 × 28 列，无缺失），用 Matplotlib 3×3 九宫格把气温、降水、湿度、天气类型、月度气温矩阵等放到同一张图里做城市间横向对比。

| 项目 | 说明 |
|---|---|
| 分析对象 | 福州（Fuzhou）、上海（Shanghai）、北京（Beijing） |
| 时间范围 | 2024-01-01 ~ 2024-12-31（闰年 366 天） |
| 数据规模 | 3 城 × 366 天 = 1,098 行、28 列，无缺失值 |
| 数据说明 | 带季节周期的随机模型模拟生成（固定随机种子 42），量级贴近真实气候，**不具真实气象含义，不可用于真实气候结论** |

**数据字段**

| 分组 | 字段 | 范围 / 取值 |
|---|---|---|
| 维度 | `date`、`city`、`season`、`month`、`day_of_year`、`weekday`、`is_weekend`、`weather_type` | 3 城；7 类天气（Sunny / Partly Cloudy / Overcast / 三档 Rain / Thunderstorm） |
| 气温（℃） | `temp_avg`、`temp_max`、`temp_min`、`temp_range`、`apparent_temp` | 日均 −6.2 ~ 34.7 |
| 降水 / 湿度 | `precipitation`、`precip_probability`、`humidity`、`cloud_cover` | 降水 0 ~ 42.1 mm；湿度 27% ~ 99% |
| 气压 / 风 | `pressure`、`wind_speed`、`wind_direction` | 991 ~ 1028 hPa；2.5 ~ 50.8 km/h |
| 天文 / 空气 | `sunshine_hours`、`daylight_hours`、`sunrise`、`sunset`、`uv_index`、`visibility`、`aqi`、`pm25` | AQI 12 ~ 188 |

## 分析目标

1. 用 9 个子图覆盖**折线 + 填充、多线、柱状、直方图、散点、箱线、水平条形、热力图**等常见图型，把 28 列天气数据中关键维度全部可视化；
2. 在多城市对比中回答三个问题：**冷暖差异、降水节律差异、湿度与气温的关系**；
3. 形成一张版式统一、配色一致、可直接复用的统计图成果。

## 分析过程

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
    A(["🌤️ 天气数据<br/>weather_data.csv<br/>3 城 × 366 天<br/>28 个字段"])
    B("🧹 读取与聚合<br/>解析日期 · 分城<br/>月度均值 · 透视表")
    C("🎨 搭建 3×3 画布<br/>subplots(3, 3)<br/>axes.ravel()<br/>依次绘制")
    D("📉 绘制九宫格<br/>折线·柱状·直方图<br/>散点·箱线·热力图")
    E(["✨ 统一风格<br/>城市配色 · 标题<br/>图例 · 字号统一<br/>导出 统计图.png"])

    A --> B --> C --> D --> E

    classDef raw fill:#E0F2FE,stroke:#0EA5E9,stroke-width:1.5px,color:#0C4A6E
    classDef step fill:#F8FAFC,stroke:#94A3B8,stroke-width:1.5px,color:#1E293B
    classDef core fill:#EDE9FE,stroke:#8B5CF6,stroke-width:1.5px,color:#4C1D95
    classDef out fill:#FEF3C7,stroke:#F59E0B,stroke-width:1.5px,color:#78350F
    class A raw
    class B,C step
    class D core
    class E out
    linkStyle default stroke:#94A3B8,stroke-width:1.5px
```

## 图表说明（`各城市天气参数统计图.png`，3×3）

| # | 位置 | 图型 | 数据 / 口径 |
|---|---|---|---|
| 1 | 行 1 左 | 折线 + 区间填充 | 福州逐日 `temp_min ~ temp_max` 区间 + `temp_avg` 均值线 |
| 2 | 行 1 中 | 多线折线 | 三城 `temp_avg` 按月中位数均值，带圆点标记 |
| 3 | 行 1 右 | 分组柱状图 | 季节 × 城市 降水总量（sum） |
| 4 | 行 2 左 | 直方图 + 均值线 | 福州 `temp_avg`，30 分箱，虚线标注年均 20.2℃ |
| 5 | 行 2 中 | 分组散点 | 三城逐日 `temp_avg` × `humidity`，按城市着色 |
| 6 | 行 2 右 | 分组柱状图 | 月份 × 城市 降水总量（sum） |
| 7 | 行 3 左 | 箱线图 | 12 个月气温分布（`patch_artist`，隐藏离群点） |
| 8 | 行 3 中 | 水平条形图 | 福州 `weather_type` 计数，按数量降序 |
| 9 | 行 3 右 | 热力图 + colorbar | 城市 × 月份 `temp_avg` 均值矩阵（`RdYlBu_r`） |

## 核心结论

**1️⃣ 纬度决定冷暖：年均温 福州 20.2℃ > 上海 17.3℃ > 北京 12.8%，越往北季节振幅越大**

| 城市 | 年均温 | 最冷月均温 | 最热月均温 | 年振幅 | 昼夜温差均值 |
|---|---:|---:|---:|---:|---:|
| 福州 | 20.2℃ | 1 月 11.6℃ | 7 月 29.4℃ | 17.8℃ | 5.7℃ |
| 上海 | 17.3℃ | 1 月 5.6℃ | 8 月 29.4℃ | 23.8℃ | 5.3℃ |
| 北京 | 12.8℃ | 1 月 −0.3℃ | 7 月 27.1℃ | 27.4℃ | 7.7℃ |

- 1 月福州与北京月均温相差 **11.9℃**，7—8 月三城几乎追平（27 ~ 29℃）——**冬季南北差异远大于夏季**；
- 北京年振幅是福州的 1.5 倍、昼夜温差最大（7.7℃），大陆性特征明显；福州全年月均温都在 10℃ 以上。

**2️⃣ 雨热同期、南湿北干：年降水 福州 935 mm > 上海 818 mm > 北京 471 mm，季节分配完全不同**

| 城市 | 年降水 | 春季 | 夏季 | 秋季 | 冬季 | 雨日数 |
|---|---:|---:|---:|---:|---:|---:|
| 福州 | 935 mm | **323（34.5%）** | 293 | 71 | 248 | 126 天 |
| 上海 | 818 mm | 204 | **268（32.8%）** | 149 | 197 | 125 天 |
| 北京 | 471 mm | 121 | **225（47.8%）** | 95 | **30（6.4%）** | 73 天 |

- 北京降水高度集中在夏季（近一半），冬季几乎无雨；福州、上海四季有雨，冬季仍分别有 248 mm、197 mm；
- 福州、上海雨日超过 125 天（约占全年 1/3），北京仅 73 天——南方多绵绵细雨，北京多集中降水。

**3️⃣ 湿度与气温呈明显负相关：气温越高、相对湿度越低**

- 相关系数（`temp_avg` 与 `humidity`）：**北京 −0.82、上海 −0.78、福州 −0.68**；
- 年均湿度 福州 79.1% > 上海 76.5% > 北京 55.9%，散点图中三城明显分层：福州落在高湿区，北京落在低湿区。

**4️⃣ 福州天气以多云为主，雨天占三分之一**

- Partly Cloudy 155 天（42.4%）居首，Sunny 62 天（16.9%），Overcast 23 天；
- 降雨类（小雨 62 + 中雨 43 + 大雨 16 + 雷阵雨 5）共 **126 天、占 34.4%**，与雨日数完全吻合；雷阵雨仅 5 天。

**5️⃣ 热力图与箱线图互相印证：全年气温单峰分布，7—8 月为峰值**

- 三城同步在 6—8 月进入 24℃ 以上高温区（深红），1—2 月为全年低谷（深蓝）；
- 箱线图中位数由 1 月约 6℃ 逐月升至 7—8 月 28℃ 上下后对称回落，2 月与 11 月箱体最长（月内波动大）；
- 直方图显示福州气温集中在 13 ~ 30℃，均值 20.2℃，极端值天数少。

## 产出文件与保存位置

| 文件（相对 `weather_for_plt/`） | 说明 |
|---|---|
| `各城市天气参数统计图.png` | **图表成果**：3×3 九宫格统计图（约 3600×2700 px，dpi=180） |
| `plt_weather.ipynb` | 全部分析与绘图代码 |
| `weather_data.csv` | 原始数据（1,098 行 × 28 列） |
| `generate_weather_data.py` | 数据生成脚本（改 `SEED` / `CITIES` 可重新生成） |
| `README.md` | 本说明（项目集 README） |

---

## 📁 目录结构

```
Data_analysis/
├── README.md                         # 本文件：两个项目的总览说明
├── Mall_data_analysis/               # 项目一：线上电商年度经营数据分析
│   ├── Analysis_mall.ipynb           # 全流程分析代码
│   ├── mall_data/                    # 原始数据 + 数据字典
│   ├── mall_data_clean/data_clean.csv
│   ├── kpi/                          # month_kpi / channel_kpi / category_kpi
│   ├── RFM/                          # customer_RFM / customer_RFM_clear
│   ├── ABC_Classify/                 # classify_by_category / classify_by_customer
│   └── conversion_rate/              # monthly_conversion_rate
└── weather_for_plt/                  # 项目二：城市天气数据可视化分析
    ├── plt_weather.ipynb             # 九宫格绘图代码
    ├── 各城市天气参数统计图.png       # 图表成果
    ├── weather_data.csv              # 天气数据
    ├── generate_weather_data.py      # 数据生成脚本
    └── README.md                     # 项目说明
```

---

## ⚙️ 复现步骤

1. 安装依赖：`pip install pandas numpy matplotlib jupyter`
2. **电商项目**：打开 `Mall_data_analysis/Analysis_mall.ipynb`，将第 2 个代码单元的 `Base` 改为本地 `mall_data/` 路径，依次运行全部单元格，结果 CSV 写入各子目录（`utf-8-sig` 编码，Excel 可直接打开）；
3. **天气项目**：打开 `weather_for_plt/plt_weather.ipynb`，确认 `work_place` 指向本目录，依次运行。

---

## 📐 口径与备注

- **电商**：频次 F 的档位阈值（20 / 80 次）相对当前样本偏宽，多数客户集中在 F0，后续可按复购分布重划；`amount` 按 `quantity × unit_price` 计算，`discount_rate` 已填 0 但未叠加到金额，如需实收口径可乘 `(1 − discount_rate)`。
- **天气**：子图 4 直方图实际只用福州数据、标题为「各地区年度气温统计」；子图 7 箱线图取全城市数据、标题为「福州各月气温分布」；子图 2 配色与其余子图的 `COLOR_LISTS` 主配色不一致；子图 5、6 的图例文字顺序与城市字母序（北京、福州、上海）不一致导致串位。以上已如实标注，修复后可再对外展示。
- 两个项目的数据集均为**模拟数据**，用于分析方法与可视化呈现，结论仅在该数据集内成立。