"""
analysis_1.py —— 阶段 M2 ~ M5（这里是你写的地方）

用法：先跑一次，看自己做到哪一步了：

    & "C:\\Users\\等天黑\\AppData\\Local\\Programs\\Python\\Python310\\python.exe"
    "C:\\Users\\等天黑\\Desktop\\Python_learning\\data_analysis_From_Codex\\project\\analysis_1.py"

每个函数都是一个 TODO。写之前先看它的"验收标准"，写完再运行，
检查输出文件和验收标准对不对得上。写完一版发我，我改。
"""

from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
OUT.mkdir(exist_ok=True)

# 阶段 1 的产物。所有阶段都从这张宽表出发，不要回头去读原始 CSV
CLEAN = OUT / "clean_orders.csv"


def load():
    """读宽表。什么都没做，只是帮你把常用派生指标准备好。"""
    df = pd.read_csv(CLEAN, parse_dates=["order_date"])
    return df


# ============================================================ M2
def m2_kpi(df):
    """
    M2 核心指标体系

    要产出 3 个文件：
      output/kpi_monthly.csv     index=month(1~12)，列：GMV、订单数、客单价、毛利率、GMV环比
      output/kpi_channel.csv     index=channel，列：订单数、GMV、GMV占比、客单价、客户数
      output/kpi_category.csv    index=category，列：订单数、GMV、GMV占比、毛利率、销量

    验收标准：
      1) kpi_monthly 有 12 行，GMV 列加总 == 1,366,179（误差 0）
      2) kpi_channel 的 GMV 加总 == 1,366,179
      3) 客单价 = GMV / 订单数，且整体客单价 == 380 左右
      4) 环比列第一行（1 月）是 NaN，因为去年 12 月没有数据 —— 想清楚这行为什么不能填 0

    提示：groupby + agg，参考 l4_groupby_merge.py 第 3 节。
    """
    raise NotImplementedError("M2 还没写。先做 monthly，跑通了再做另外两个。")


# ============================================================ M3
def m3_rfm(df):
    """
    M3 RFM 用户分层

    产出 output/rfm.csv，每个客户一行：
      customer_id, R, F, M, R_score, F_score, M_score, segment

    口径（重要，别改）：
      快照日 = 2024-12-31
      R = 快照日 - 该客户最后一次下单日（天）
      F = 该客户的订单数（nunique order_id）
      M = 该客户的累计 GMV

    打分（业务阈值，不是统计阈值）：
      R: <=30 天 → 3；31~90 → 2；>90 → 1
      F: >=6 次 → 3；3~5 → 2；<=2 → 1
      M: >=800 元 → 3；300~800 → 2；<300 → 1

    分段：把三个分数拼起来命名 8 类，例如 333 = "重要价值客户"，111 = "流失客户"

    验收标准：
      1) rfm.csv 有 652 行
      2) 8 类客户的人数加总 == 652
      3) 每类客户的 M 加总 == 1,366,179
      4) 高价值层（R=3,F=3,M=3）的人数占比和 GMV 占比，能写成一句话结论

    提示：先 groupby("customer_id").agg(R=..., F=..., M=...)，
          再用 pd.cut 分档；pd.cut 的 bins 边界要写 [0,30,90,9999]。
    """
    raise NotImplementedError("M3 还没写。这是简历里最值钱的一段，慢慢写。")


# ============================================================ M4
def m4_product_traffic(df):
    """
    M4 商品 ABC 分类 + 流量漏斗

    产出：
      output/abc.csv     每个商品一行：product_id, product_name, GMV, GMV占比, 累计占比, ABC等级
      output/07_帕累托.png
      output/08_流量漏斗.png

    ABC 规则：
      按 GMV 降序 → 算累计占比 → 0~70% 为 A，70~90% 为 B，其余 C

    流量漏斗用 ../data/web_traffic.csv：
      全年 UV、下单数、转化率(orders/uv)、客单价(gmv/orders)

    验收标准：
      1) A 类商品数 <= 10 个（帕累托的典型结果）
      2) 能回答：是不是 20% 的 SKU 贡献了 70%+ 的 GMV？
      3) 转化率按月算出来，能不能看出哪个月最差？

    提示：累计占比用 (gmv / gmv.sum()).cumsum()。
    """
    raise NotImplementedError("M4 还没写。")


# ============================================================ M5
def m5_report(df):
    """
    M5 结论页 → 产出 output/分析报告.md

    结构（照着写，别自创）：
      1. 一句话结论
      2. 三个发现（每个：现象 → 数字 → 为什么）
      3. 三条建议（每条：对应哪个发现 → 具体动作 → 观测指标）
      4. 局限与假设（至少写 3 条）

    验收标准：
      · 每个发现里的数字，都能在 M2~M4 的某个 csv 里找到出处
      · 每条建议都能被执行（"加强运营"这种不算建议）
      · 局限里要承认：样本只有一年、看不到同比；RFM 阈值是业务判断不是最优解

    提示：报告用 markdown 写，最后可以直接转 Word 或幻灯片。
    """
    raise NotImplementedError("M5 最后做。前面四个阶段的数字齐了，这一页半自动就能写出来。")


# ============================================================ 进度追踪
def progress():
    checks = [
        ("M1 数据体检", OUT / "clean_orders.csv", "宽表已生成"),
        ("M2 核心指标", OUT / "kpi_monthly.csv", "月度/渠道/品类 三张表"),
        ("M3 RFM 分层", OUT / "rfm.csv", "652 行，8 类"),
        ("M4 商品与流量", OUT / "abc.csv", "ABC 表 + 2 张图"),
        ("M5 分析报告", OUT / "分析报告.md", "最终交付物"),
    ]
    print("=" * 58)
    print("简历项目进度")
    print("=" * 58)
    for name, path, desc in checks:
        mark = "✓ 已完成" if path.exists() else "○ 待完成"
        print(f"  {mark}  {name:<14} {desc}")
    done = sum(1 for _, p, _ in checks if p.exists())
    print("-" * 58)
    print(f"  进度：{done} / {len(checks)}")
    if done < len(checks):
        nxt = next(n for n, p, _ in checks if not p.exists())
        print(f"  下一步：{nxt}")


if __name__ == "__main__":
    progress()
    if CLEAN.exists():
        df = load()
        print(f"\n宽表可读：{df.shape[0]} 行 × {df.shape[1]} 列，"
              f"日期范围 {df['order_date'].min():%Y-%m-%d} ~ {df['order_date'].max():%Y-%m-%d}")
    else:
        print("\n先跑 step1_inspect.py 生成 clean_orders.csv")
