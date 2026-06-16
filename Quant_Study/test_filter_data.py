import pandas as pd

# 模拟时间 + K线数据
data = {
    "time": ["2026-06-11 09:00", "2026-06-11 09:05", "2026-06-11 09:10"],
    "open": [3790, 3792, 3798],
    "close": [3792, 3798, 3801]
}
df = pd.DataFrame(data)

# 把time设为时间索引（量化标准操作）
df["time"] = pd.to_datetime(df["time"])
df = df.set_index("time")

# 筛选收盘价 > 3795 的数据
df_filter = df[df["close"] > 3795]
print("筛选后数据：\n", df_filter)
