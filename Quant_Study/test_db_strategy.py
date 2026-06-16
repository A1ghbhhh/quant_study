import tushare as ts
import pandas as pd
from sqlalchemy import create_engine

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

# 判定金叉和死叉
df["golden_cross"] = (df["ma5"] > df["ma20"]) & (df["ma5"].shift(1) <= df["ma20"].shift(1))
df["death_cross"] = (df["ma5"] < df["ma20"]) & (df["ma5"].shift(1) >= df["ma20"].shift(1))

# 生成交易信号
def get_signal(row):
    if row["golden_cross"]:
        return 1
    elif row["death_cross"]:
        return -1
    else:
        return 0

df["signal"] = df.apply(get_signal, axis=1)

# 连接本地数据库
engine = create_engine("sqlite:///market_data.db")

# 1. 全量行情+指标+信号 写入数据库，表名 kline_strategy
df.to_sql(
    name="kline_strategy",
    con=engine,
    if_exists="replace",  # 重复运行就覆盖旧数据
    index=False
)
print("✅ 数据已写入数据库表 'kline_strategy'")

# 2. 从数据库读取数据，做二次查询
# 只查询所有做多信号
sql_long = "SELECT datetime, close, signal FROM kline_strategy WHERE signal = 1"
long_df = pd.read_sql(sql_long, con=engine)
print("\n===== 数据库读取 - 做多信号 =====")
print(long_df.head(10))

# 3. 额外查询：做空信号
sql_short = "SELECT datetime, close, signal FROM kline_strategy WHERE signal = -1"
short_df = pd.read_sql(sql_short, con=engine)
print("\n===== 数据库读取 - 做空信号 =====")
print(short_df.head(10))

# 4. 统计信息
print("\n===== 统计信息 =====")
print(f"总K线数: {len(df)}")
print(f"做多信号: {len(long_df)} 次")
print(f"做空信号: {len(short_df)} 次")
