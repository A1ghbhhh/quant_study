# 封装：简单信号判断函数
def get_signal(close, ma):
    if close > ma:
        return "long"   # 多
    elif close < ma:
        return "short" # 空
    else:
        return "hold"  # 持有

# 调用函数
res = get_signal(3800, 3790)
print("交易信号：", res)
