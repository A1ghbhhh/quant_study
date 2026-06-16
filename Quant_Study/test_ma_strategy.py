import tushare as ts
import pandas as pd

# 配置你的tushare token
ts.set_token("d03195d4bc4cfda393e9067fa824bb934ed2bb7e249db2b88ea10db5")
pro = ts.pro_api()

# 拉取A股日线数据（这里用茅台举例，可换成期货/其他标的）
df = pro.daily(ts_code="600519.SH", start_date="20250101", end_date="20260611")

# 数据预处理：时间格式化、排序、重命名（统一量化常用字段）
df["trade_date"] = pd.to_datetime(df["trade_date"])
df = df.sort_values("trade_date").reset_index(drop=True)
df.rename(columns={"trade_date":"datetime"}, inplace=True)

# 计算5日均线、20日均线（趋势策略核心）
df["ma5"] = df["close"].rolling(window=5).mean()
df["ma20"] = df["close"].rolling(window=20).mean()

# 查看前25行数据
print(df[["datetime", "close", "ma5", "ma20"]].head(25))
