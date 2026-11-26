# 数据字典

全部 CSV 都在 `data\` 下，UTF-8 with BOM 编码（Excel 直接双击打开不乱码，pandas 读进来也正常）。

业务设定：一家**会员制线上商城**，主营 6 个品类 30 个 SKU，2024 年全年 4200 单、约 800 名注册客户。
有明显的大促特征（618、双 11），客户重复购买率较高。

---

## 1. `students_scores.csv` — 学生成绩（40 行，干净）

第 1~2 课用。故意做成干净的，方便专注学语法。

| 列 | 类型 | 含义 |
|---|---|---|
| student_id | 文本 | S001 ~ S040 |
| name | 文本 | 姓名（中文，有重名风险） |
| class | 文本 | 班级 A / B / C |
| gender | 文本 | 男 / 女 |
| math | 整数 | 数学成绩，35~100 |
| english | 整数 | 英语成绩，30~100 |
| python_score | 整数 | Python 成绩 |
| attendance | 浮点 | 出勤率，0.62~1.0 |

> 注：math 与 python_score 是**人为设成正相关**的（r≈0.8），用来练相关系数。

---

## 2. `students_scores_dirty.csv` — 脏版成绩表（43 行）

第 3 课专用。在干净版基础上埋了 6 类问题，**不要直接拿去分析**：

| 问题 | 具体表现 |
|---|---|
| 重复行 | 3 行被重复插入（实际重复 2 行被识别） |
| 空值 | math / english / python_score 各有 4~5 个空；name 空 1 个；class 空 1 个 |
| 文本不统一 | class 出现 `a`、`" B"`、`"C "` 等写法 |
| 类型错误 | python_score 中混入 `85分` 这种带单位的文本，整列变成 object |
| 空格污染 | 姓名前有 `"  小林 "` 这种首尾空格 |
| 异常值 | attendance 出现 `12.0` 和 `-0.1` |

清洗目标：40 行、0 空值、分数为整数类型。答案就是 `students_clean.csv`（跑 `l3_cleaning.py` 会生成它）。

---

## 3. `mall_products.csv` — 商品表（30 行）

| 列 | 类型 | 含义 |
|---|---|---|
| product_id | 文本 | P001 ~ P030（主键） |
| product_name | 文本 | 商品名 |
| category | 文本 | 数码 / 服饰 / 家居 / 美妆 / 食品 / 图书 |
| cost | 浮点 | 成本价 |
| list_price | 浮点 | 标价（成本 × 1.4~2.4） |

---

## 4. `mall_customers.csv` — 客户表（800 行）

| 列 | 类型 | 含义 |
|---|---|---|
| customer_id | 文本 | C0001 ~ C0800（主键） |
| register_date | 日期文本 | 注册日，2023-01 ~ 2024-09 |
| city | 文本 | 10 个城市，福州占 16% |
| age | 整数 | 18~58 |
| gender | 文本 | 男 / 女 |
| member_level | 文本 | 普通 / 白银 / 黄金 / 铂金 |

> 800 人里只有 682 人在 2024 年下过单（其中 652 人有"已完成"订单），其余是沉默客户，做分母时要算进去。

---

## 5. `mall_orders.csv` — 订单表（4200 行）★ 事实表

| 列 | 类型 | 含义 |
|---|---|---|
| order_id | 文本 | SO2024xxxxx（主键，无重复） |
| order_date | 日期文本 | **读入时是字符串，要 pd.to_datetime** |
| customer_id | 文本 | 外键 → mall_customers |
| product_id | 文本 | 外键 → mall_products |
| quantity | 整数 | 1~3 |
| unit_price | 浮点 | 成交单价（标价上下浮动 ±4%） |
| discount_rate | 浮点 | 折扣率 0 / 0.05 / 0.1 / 0.15 / 0.2，**有 180 个空值** |
| channel | 文本 | 天猫 36% / 抖音 27% / 京东 25% / 私域 12% |
| status | 文本 | 已完成 86% / 已退货 8% / 待付款 6% |

### 必须自己补的三列

```python
orders["discount_rate"] = orders["discount_rate"].fillna(0)          # 空 = 没打折
orders["amount"] = orders["quantity"] * orders["unit_price"] * (1 - orders["discount_rate"])
orders["profit"] = (orders["unit_price"] * (1 - orders["discount_rate"]) - cost) * orders["quantity"]  # 需要 merge 商品表拿 cost
```

### 口径（这条最重要）

| 指标 | 口径 | 原因 |
|---|---|---|
| GMV / 销售额 | **只算 status == "已完成"** | 退货和未付款不是收入 |
| 订单数 | 同上，再 `nunique("order_id")` | 一个订单可能多行（未来数据可能拆行） |
| 客单价 AOV | GMV / 已完成订单数 | 别用全部订单数当分母 |
| 客户数 | `nunique("customer_id")` | 不能数行数 |

> 2019 年双 11 之后各平台都在讲"可确认收入"，就是这一条：**先把无效单剔掉，再算钱**。
> 面试问"你的 GMV 怎么算的"，答不上口径基本就结束了。

---

## 6. `web_traffic.csv` — 每日流量（366 行）

| 列 | 类型 | 含义 |
|---|---|---|
| date | 日期文本 | 2024 全年，每天一行 |
| pv | 整数 | 页面浏览量 |
| uv | 整数 | 独立访客 |
| orders | 整数 | 下单数 |
| gmv | 浮点 | 当日 GMV |

> 这张表是"站点视角"的漏斗数据，和订单表不是同一份快照（口径略有差异：全年 145 万 vs 137 万，
> 差额来自 traffic 里含待付款单、且两者订单数对不上）。做流量分析用它，做交易分析用订单表，**不要混着加**。

---

## 7. 生成与复现

全部数据由 `tools\make_data.py` 生成，随机种子固定为 20261110：

```powershell
& "C:\Users\等天黑\AppData\Local\Programs\Python\Python310\python.exe" "C:\Users\等天黑\Desktop\Python_learning\data_analysis\tools\make_data.py"
```

每次运行结果完全一致。所以网上找不到"标准答案"，但你自己跑两遍能对上，说明你的计算没错。
