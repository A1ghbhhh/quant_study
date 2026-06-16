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

# 只保留有信号的行
trade_df = df[df["signal"] != 0].copy()
# 计算每笔交易涨跌幅
trade_df["return"] = trade_df["close"].pct_change()

# 累计收益
trade_df["cum_return"] = (1 + trade_df["return"]).cumprod()

# 简单统计
total_trade = len(trade_df)
win_trade = len(trade_df[trade_df["return"] > 0])
win_rate = win_trade / total_trade if total_trade > 0 else 0

print(f"\n===== 策略简易绩效 =====")
print(f"总交易次数：{total_trade}")
print(f"盈利次数：{win_trade}")
print(f"胜率：{win_rate:.2%}")
print(f"累计净值：{trade_df['cum_return'].iloc[-1]:.3f}")

# 详细交易记录
print(f"\n===== 交易明细（前10笔）=====")
print(trade_df[["datetime", "close", "signal", "return", "cum_return"]].head(10))

# 盈利/亏损统计
print(f"\n===== 收益分布 =====")
print(f"平均收益率：{trade_df['return'].mean():.4f}")
print(f"最大收益：{trade_df['return'].max():.4f}")
print(f"最大亏损：{trade_df['return'].min():.4f}")
print(f"收益标准差：{trade_df['return'].std():.4f}")
