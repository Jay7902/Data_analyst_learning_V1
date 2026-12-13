# -*- coding: utf-8 -*-
"""
生成用于 Matplotlib 练习的模拟天气数据集。

输出:
    weather_data.csv  --  3 座城市 x 2024 全年（闰年 366 天）= 1098 行, 28 列

用法:
    python generate_weather_data.py

说明:
    所有数据均由带季节周期的随机模型模拟生成，只用于绘图与数据分析练习，
    不具备真实气象学意义，不能拿去做真实气候结论。
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

SEED = 42
OUT_FILE = Path(__file__).with_name("weather_data.csv")

# 每座城市的气候参数：纬度 / 经度 / 年均温 / 年振幅 / 湿度基线 / 气压基线 /
# AQI 基线 / 风速基线 / 昼夜温差 / 冬季 AQI 放大系数 / 各月降水概率 / 风向权重
CITIES = {
    "Fuzhou": {
        "lat": 26.07, "lon": 119.30,
        "mean_t": 20.3, "amp_t": 8.8,
        "hum_base": 76, "pres_base": 1008.0,
        "aqi_base": 36, "aqi_winter": 0.6,
        "wind_base": 9.0, "diurnal": 7.5,
        "rain_p": [0.28, 0.35, 0.48, 0.50, 0.55, 0.55, 0.33, 0.38, 0.32, 0.20, 0.22, 0.25],
        "wind_w": [0.08, 0.10, 0.14, 0.20, 0.20, 0.12, 0.08, 0.08],
    },
    "Shanghai": {
        "lat": 31.23, "lon": 121.47,
        "mean_t": 17.2, "amp_t": 11.5,
        "hum_base": 73, "pres_base": 1013.0,
        "aqi_base": 52, "aqi_winter": 1.1,
        "wind_base": 13.0, "diurnal": 7.0,
        "rain_p": [0.30, 0.33, 0.42, 0.40, 0.42, 0.45, 0.35, 0.33, 0.30, 0.24, 0.25, 0.26],
        "wind_w": [0.12, 0.12, 0.14, 0.18, 0.16, 0.10, 0.09, 0.09],
    },
    "Beijing": {
        "lat": 39.90, "lon": 116.40,
        "mean_t": 12.8, "amp_t": 14.8,
        "hum_base": 54, "pres_base": 1015.0,
        "aqi_base": 75, "aqi_winter": 1.9,
        "wind_base": 15.0, "diurnal": 10.0,
        "rain_p": [0.10, 0.12, 0.15, 0.16, 0.20, 0.28, 0.42, 0.38, 0.25, 0.16, 0.10, 0.08],
        "wind_w": [0.18, 0.14, 0.12, 0.12, 0.10, 0.08, 0.12, 0.14],
    },
}

WIND_DIRS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

days = pd.date_range("2024-01-01", "2024-12-31", freq="D")
doy = days.dayofyear.to_numpy()
month_arr = days.month.to_numpy()
n = len(days)

rng = np.random.default_rng(SEED)
frames = []

for city, cfg in CITIES.items():
    lat, lon = cfg["lat"], cfg["lon"]

    # ---------- 气温：年周期 + 自回归扰动（让相邻几天有连续性） ----------
    seasonal = -np.cos(2 * np.pi * (doy - 15) / 366.0)  # 1 月中旬 -1，7 月中旬 +1
    ar = np.zeros(n)
    for i in range(1, n):
        ar[i] = 0.72 * ar[i - 1] + rng.normal(0, 1.9)
    temp_avg = cfg["mean_t"] + cfg["amp_t"] * seasonal + ar

    # ---------- 降水 ----------
    rain_p = np.array(cfg["rain_p"])[month_arr - 1]
    is_rain = rng.random(n) < rain_p
    # 降水强度用三段混合：小雨占多数，中雨次之，大雨最少
    u = rng.random(n)
    amount = np.select(
        [u < 0.60, u < 0.87],
        [rng.gamma(1.0, 1.7, n), rng.gamma(2.0, 4.5, n)],
        default=rng.gamma(3.0, 7.5, n),
    )
    precip = np.round(np.where(is_rain, amount, 0.0), 1)

    # ---------- 云量 ----------
    cloud = np.where(is_rain, rng.integers(78, 101, n), rng.beta(2, 3, n) * 95)
    cloud = np.clip(np.round(cloud), 0, 100).astype(int)

    # ---------- 湿度 ----------
    humidity = cfg["hum_base"] - 1.1 * (temp_avg - cfg["mean_t"]) + 10 * is_rain + rng.normal(0, 6, n)
    humidity = np.clip(np.round(humidity), 20, 99).astype(int)

    # ---------- 风 ----------
    wind_speed = np.clip(rng.lognormal(np.log(cfg["wind_base"]), 0.45, n), 1.5, 55)
    wind_speed = np.round(wind_speed, 1)
    wind_direction = rng.choice(WIND_DIRS, size=n, p=np.array(cfg["wind_w"]) / sum(cfg["wind_w"]))

    # ---------- 气压 ----------
    pressure = cfg["pres_base"] - 5 * seasonal - 3 * is_rain + rng.normal(0, 4, n)
    pressure = np.round(pressure, 1)

    # ---------- 昼夜温差 -> 最高 / 最低 / 平均 ----------
    diurnal = cfg["diurnal"] * (1 - 0.45 * cloud / 100) + rng.normal(0, 1.0, n)
    diurnal = np.clip(diurnal, 2.0, 16.0)
    temp_max = temp_avg + diurnal / 2
    temp_min = temp_avg - diurnal / 2
    temp_avg = (temp_max + temp_min) / 2

    # ---------- 体感温度 ----------
    apparent = np.where(
        temp_avg >= 26,
        temp_avg + 0.06 * (humidity - 60) - 0.10 * wind_speed,
        temp_avg - 0.20 * wind_speed * (1 - humidity / 100),
    )

    # ---------- AQI / PM2.5 ----------
    winter_factor = np.maximum(-seasonal, 0)  # 0~1，冬季越大
    aqi = (
        cfg["aqi_base"]
        + cfg["aqi_winter"] * winter_factor * 45
        - 0.9 * (wind_speed - cfg["wind_base"])
        + rng.normal(0, 14, n)
    )
    aqi = np.where(is_rain, aqi * 0.65, aqi)
    aqi = np.clip(np.round(aqi), 12, 320).astype(int)
    pm25 = np.clip(np.round(aqi * 0.62 + rng.normal(0, 4, n), 1), 4, 260)

    # ---------- 能见度 ----------
    visibility = (
        30
        - 0.6 * np.minimum(precip, 20)
        - 0.06 * np.maximum(humidity - 70, 0)
        - 0.05 * np.maximum(aqi - 80, 0)
        + rng.normal(0, 2.5, n)
    )
    visibility = np.clip(np.round(visibility, 1), 0.5, 35)

    # ---------- 天文量：太阳赤纬 -> 白昼长度 -> 日出日落 ----------
    decl = 23.44 * np.sin(2 * np.pi * (doy - 81) / 365.0)  # 太阳赤纬（度）
    cos_h = np.clip(-np.tan(np.radians(lat)) * np.tan(np.radians(decl)), -1, 1)
    daylight = 24 * np.arccos(cos_h) / np.pi  # 白昼小时数
    solar_noon = 12 + (120 - lon) / 15         # 东八区以 120°E 为标准经线
    sunrise_h = solar_noon - daylight / 2
    sunset_h = solar_noon + daylight / 2

    def fmt_hour(h):
        h = h % 24
        hh = int(h)
        mm = int(round((h - hh) * 60))
        if mm == 60:
            hh, mm = hh + 1, 0
        return f"{hh:02d}:{mm:02d}"

    sunrise = [fmt_hour(x) for x in sunrise_h]
    sunset = [fmt_hour(x) for x in sunset_h]

    # ---------- 紫外线指数 ----------
    noon_elev = 90 - np.abs(lat - decl)
    uv_index = 11 * np.sin(np.radians(np.clip(noon_elev, 0, 90))) ** 1.3 * (1 - 0.75 * cloud / 100)
    uv_index = np.clip(np.round(uv_index), 0, 12).astype(int)

    # ---------- 日照时数 ----------
    sunshine = daylight * (1 - cloud / 100) * rng.uniform(0.85, 1.10, n)
    sunshine = np.clip(np.round(sunshine, 1), 0, np.round(daylight, 1))

    # ---------- 降水概率 ----------
    precip_prob = np.clip(100 * (0.08 + 0.7 * cloud / 100 + 0.15 * is_rain), 0, 99)
    precip_prob = np.round(precip_prob).astype(int)

    # ---------- 天气类型 ----------
    weather_type = []
    for i in range(n):
        p, c = precip[i], cloud[i]
        if p == 0:
            if c < 25:
                weather_type.append("Sunny")
            elif c < 60:
                weather_type.append("Partly Cloudy")
            else:
                weather_type.append("Overcast")
        elif p < 3:
            weather_type.append("Light Rain")
        elif p < 15:
            weather_type.append("Moderate Rain")
        elif p < 30:
            weather_type.append("Heavy Rain")
        else:
            weather_type.append("Thunderstorm")

    # ---------- 组装 ----------
    frame = pd.DataFrame({
        "date": days.strftime("%Y-%m-%d"),
        "city": city,
        "season": [["Winter", "Spring", "Summer", "Autumn"][(m % 12) // 3] for m in month_arr],
        "month": month_arr,
        "day_of_year": doy,
        "weekday": days.day_name(),
        "is_weekend": (days.dayofweek >= 5).astype(int),
        "weather_type": weather_type,
        "temp_max": np.round(temp_max, 1),
        "temp_min": np.round(temp_min, 1),
        "temp_avg": np.round(temp_avg, 1),
        "temp_range": np.round(temp_max - temp_min, 1),
        "apparent_temp": np.round(apparent, 1),
        "humidity": humidity,
        "pressure": pressure,
        "wind_speed": wind_speed,
        "wind_direction": wind_direction,
        "precipitation": precip,
        "precip_probability": precip_prob,
        "cloud_cover": cloud,
        "sunshine_hours": sunshine,
        "daylight_hours": np.round(daylight, 1),
        "sunrise": sunrise,
        "sunset": sunset,
        "uv_index": uv_index,
        "visibility": visibility,
        "aqi": aqi,
        "pm25": pm25,
    })
    frames.append(frame)

df = pd.concat(frames, ignore_index=True)
df.to_csv(OUT_FILE, index=False, encoding="utf-8")

print(f"已生成: {OUT_FILE}")
print(f"形状: {df.shape[0]} 行 x {df.shape[1]} 列")
print("缺失值总数:", int(df.isna().sum().sum()))
print(df.groupby("city")[["temp_avg", "humidity", "precipitation", "aqi"]].mean().round(2).to_string())
