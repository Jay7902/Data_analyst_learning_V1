# 天气数据集 · Matplotlib 3×3 练习版

一份为「3×3 九宫格」练习准备的模拟天气数据：**3 座城市 × 2024 全年 366 天 = 1098 行，28 列**，20 个数值维度 + 8 个分类维度，足够填满 9 个格子的不同图型。

> 数据由随机模型模拟生成，量级贴近真实气候，但**不可用于真实气象分析**。

---

## 一、文件清单

| 文件 | 说明 |
| --- | --- |
| `weather_data.csv` | 主数据，UTF-8 编码，1098 行 × 28 列，无缺失值 |
| `README.md` | 本说明 |
| `demo_3x3.py` | **可直接运行的 3×3 完整示例**（9 个格子 = 9 种图型） |
| `demo_3x3.png` | 上面脚本跑出来的成图，可当目标效果参考 |
| `generate_weather_data.py` | 数据生成脚本，改 `SEED` 或 `CITIES` 可重新生成 |

---

## 二、字段说明

### 维度字段

| 列名 | 含义 | 类型 | 取值 |
| --- | --- | --- | --- |
| `date` | 日期 | 字符串 | 2024-01-01 ~ 2024-12-31（366 天） |
| `city` | 城市 | 分类 | Fuzhou（福州）/ Shanghai（上海）/ Beijing（北京） |
| `season` | 季节 | 分类 | Spring / Summer / Autumn / Winter |
| `month` | 月份 | 整数 | 1 ~ 12 |
| `day_of_year` | 年内第几天 | 整数 | 1 ~ 366 |
| `weekday` | 星期 | 分类 | Monday ~ Sunday |
| `is_weekend` | 是否周末 | 整数 | 0 = 工作日，1 = 周末 |
| `weather_type` | 天气类型 | 分类 | Sunny / Partly Cloudy / Overcast / Light Rain / Moderate Rain / Heavy Rain / Thunderstorm |

### 温度（℃）

| 列名 | 含义 | 范围 |
| --- | --- | --- |
| `temp_max` / `temp_min` | 当日最高 / 最低气温 | -1.7 ~ 37.2 / -10.8 ~ 32.6 |
| `temp_avg` | 日均气温 | -6.2 ~ 34.7 |
| `temp_range` | 昼夜温差 | 2.0 ~ 11.7 |
| `apparent_temp` | 体感温度 | -7.0 ~ 34.9 |

### 降水、湿度、风

| 列名 | 含义 | 范围 |
| --- | --- | --- |
| `precipitation` | 日降水量（mm），非雨天为 0 | 0 ~ 42.1 |
| `precip_probability` | 降水概率（%） | 9 ~ 93 |
| `humidity` | 相对湿度（%） | 27 ~ 99 |
| `cloud_cover` | 云量（%） | 1 ~ 100 |
| `pressure` | 海平面气压（hPa） | 991.3 ~ 1028.4 |
| `wind_speed` | 风速（km/h） | 2.5 ~ 50.8 |
| `wind_direction` | 风向 | N / NE / E / SE / S / SW / W / NW |

### 天文与空气质量

| 列名 | 含义 | 范围 |
| --- | --- | --- |
| `sunshine_hours` | 实际日照时数 | 0 ~ 14.8 |
| `daylight_hours` | 理论白昼长度 | 9.2 ~ 14.8 |
| `sunrise` / `sunset` | 日出 / 日落时刻 | 形如 `06:51` |
| `uv_index` | 紫外线指数 | 1 ~ 10 |
| `visibility` | 能见度（km） | 10.8 ~ 35.0 |
| `aqi` | 空气质量指数 | 12 ~ 188 |
| `pm25` | PM2.5 浓度（μg/m³） | 4 ~ 118.5 |

### 数据里的三条规律（画图时可验证）

1. **纬度定气温**：北京年振幅最大（1 月 -0.3℃、7 月 27℃），福州最平缓且整体偏暖。
2. **雨热同期**：福州、上海春夏多雨，北京 7—8 月集中降水，冬季几乎无雨。
3. **AQI 与季节、风速负相关**：北京冬季最高，风速越大 AQI 越低，下雨会"洗"空气。

---

## 三、快速开始

```python
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False

df = pd.read_csv("weather_data.csv", parse_dates=["date"])

print(df.shape)
print(df.groupby("city")["temp_avg"].mean())
fz = df[df["city"] == "Fuzhou"]
```

英文分类值想换中文再画图：

```python
cn_weather = {
    "Sunny": "晴", "Partly Cloudy": "多云", "Overcast": "阴",
    "Light Rain": "小雨", "Moderate Rain": "中雨",
    "Heavy Rain": "大雨", "Thunderstorm": "雷阵雨",
}
df["weather_cn"] = df["weather_type"].map(cn_weather)
```

---

## 四、3×3 九宫格方案

### 方案 A：9 个格子 = 9 种图型（推荐）

每个格子只练一种图形，一圈下来 matplotlib 常用图型全覆盖。

```
① 折线+填充带    ② 柱状（时间序列）   ③ 多线对比
④ 直方图         ⑤ 散点（分组着色）   ⑥ 箱线图
⑦ 分组柱状       ⑧ 水平条形+数值标注  ⑨ 热力图+colorbar
```

| 位置 | 图型 | 用什么数据 | 练到的 API |
| --- | --- | --- | --- |
| ① | 折线 + 区间填充 | 福州 `temp_min / temp_max / temp_avg` | `plot`、`fill_between`、`legend` |
| ② | 柱状图 | 福州逐日 `precipitation` | `bar`、日期轴、`width=1` |
| ③ | 多线对比 | 三城按月聚合 `temp_avg` | `groupby`、`marker`、`legend` |
| ④ | 直方图 | 福州 `temp_avg` | `hist`、`bins`、`axvline` 均值线 |
| ⑤ | 分组散点 | `temp_avg` vs `humidity`，按城市着色 | `scatter`、`alpha`、`s` |
| ⑥ | 箱线图 | 12 个月的 `temp_avg` | `boxplot`、`patch_artist`、上下须 |
| ⑦ | 分组柱状 | `pivot_table` 后各月累计降水 | `DataFrame.plot(kind="bar")` |
| ⑧ | 水平条形 | 福州 `weather_type` 计数 | `barh`、`text` 标注、`invert_yaxis` |
| ⑨ | 热力图 | 城市 × 月份 平均气温矩阵 | `imshow`、`colorbar`、刻度替换 |

### 方案 B：城市仪表盘

3 行 = 3 座城市，3 列 = 气温 / 降水 / 空气质量，每行讲一座城市的故事。适合练习**同结构子图复用**（一个 `for` 循环画完九格）。

---

## 五、模板骨架

```python
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["font.size"] = 10

df = pd.read_csv("weather_data.csv", parse_dates=["date"])
fz = df[df["city"] == "Fuzhou"].sort_values("date")

fig, axes = plt.subplots(3, 3, figsize=(14, 11), constrained_layout=True)
axes = axes.ravel()          # 拉平成一维，axes[0] ~ axes[8]

# ① 折线 + 填充带
axes[0].fill_between(fz["date"], fz["temp_min"], fz["temp_max"],
                     color="#2E86AB", alpha=0.22)
axes[0].plot(fz["date"], fz["temp_avg"], color="#1F4E5F", lw=1.1)
axes[0].set_title("① 福州全年气温")
axes[0].tick_params(labelsize=8)

# ② 柱状图
axes[1].bar(fz["date"], fz["precipitation"], width=1.0, color="#4C9F70")
axes[1].set_title("② 逐日降水量")
axes[1].tick_params(labelsize=8)

# 其余格子按顺序填，先关掉未用的
for ax in axes[2:]:
    ax.axis("off")

fig.suptitle("天气数据 3×3", fontsize=18, fontweight="bold")
plt.savefig("weather_3x3.png", dpi=150, bbox_inches="tight")
plt.show()
```

**9 个格子的完整代码在 `demo_3x3.py` 里**，直接运行即可出图，然后逐个替换成自己的画法。

---

## 六、3×3 避坑清单

1. **画布尺寸**：`figsize=(14, 11)` 配 `constrained_layout=True`，比 `tight_layout()` 更适合九宫格，不会反复告警。
2. **字号分三层**：`suptitle` 18，子图标题 10~11，刻度 7~8。9 个格子共用一个字号一定糊。
3. **`axes` 是二维数组**，先 `axes = axes.ravel()` 变成一维，按 `axes[0]`~`axes[8]` 顺序取，别写 `axes[0,0]` 写到眼花。
4. **日期要先 `parse_dates`**，否则 X 轴全是字符串挤成一团。
5. **城市配色全图统一**：福州 `#2E86AB`、上海 `#E07A5F`、北京 `#81B29A`，九个格子复用同一套。
6. **箱线图分月**别用 `df.boxplot(by="month")` 不传 `ax`，它会自己开新图；手动用列表 `[df[df.month==m].temp_avg for m in range(1,13)]`。
7. **热力图**默认 `imshow` 会压缩长宽比，加 `aspect="auto"` 铺满格子。
8. **保存用 `dpi=150, bbox_inches="tight"`**，14×11 英寸约 2100×1650 像素，写报告够用。
9. **每格只讲一件事**，一个格子塞三条线以上，九宫格就变成噪音墙。

---

## 七、练习节奏

1. 先跑 `demo_3x3.py`，看清楚 9 个格子各要什么效果；
2. 把 9 个格子逐个改成自己的写法（换城市、换变量、换配色）；
3. 再挑战方案 B：用 `for` 循环一次生成城市仪表盘；
4. 有余力把某一格做成放大版成品图，练注释和图例。

改数据：编辑 `generate_weather_data.py` 里的 `SEED` 或 `CITIES` 参数，重新运行即可。
