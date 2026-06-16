close_price = 3800
ma5 = 3790  # 5日均线

# 逻辑：收盘价上穿5日均线 → 做多信号
if close_price > ma5:
    print("触发做多信号")
elif close_price < ma5:
    print("触发做空信号")
else:
    print("无交易信号")
