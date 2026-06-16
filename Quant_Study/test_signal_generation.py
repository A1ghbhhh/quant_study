import tushare as ts
import pandas as pd

# 配置你的tushare token
ts.set_token("d03195d4bc4cfda393e9067fa824bb934ed2bb7e249db2b88ea10db5")
pro = ts.pro_api()

# 拉取A股日线数据
df = pro.daily(ts_code="600519.SH", start_date="20250101", end_date="20260611")

# 数据预处理
df["trade_date"] = pd.to_datetime(df["trade_date"])
df = df.sort_values("trade_date").reset_index(drop=True)
df.rename(columns={"trade_date":"datetime"}, inplace=True)

# 计算均线
df["ma5"] = df["close"].rolling(window=5).mean()
df["ma20"] = df["close"].rolling(window=20).mean()

# 判定金叉：短期均线上穿长期均线
df["golden_cross"] = (df["ma5"] > df["ma20"]) & (df["ma5"].shift(1) <= df["ma20"].shift(1))
# 判定死叉：短期均线下穿长期均线
df["death_cross"] = (df["ma5"] < df["ma20"]) & (df["ma5"].shift(1) >= df["ma20"].shift(1))

# 生成最终交易信号：1=做多，-1=做空，0=无信号
def get_signal(row):
    if row["golden_cross"]:
        return 1
    elif row["death_cross"]:
        return -1
    else:
        return 0

df["signal"] = df.apply(get_signal, axis=1)

# 筛选出所有交易信号
signal_df = df[df["signal"] != 0][["datetime", "close", "ma5", "ma20", "signal"]]
print("\n===== 交易信号清单 =====")
print(signal_df)
