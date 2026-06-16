import numpy as np

# 模拟一组收盘价
close_arr = np.array([3780, 3788, 3795, 3802, 3800])

# 5日均线
ma5 = np.mean(close_arr)
print("5日均线：", ma5)

# 收益率 (后价/前价 - 1)
ret = np.diff(close_arr) / close_arr[:-1]
print("每根K线收益率：", ret)

# 波动率（标准差）
vol = np.std(ret)
print("波动率：", vol)
