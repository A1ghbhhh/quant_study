import numpy as np

# 模拟一组收盘价
close_arr = np.array([3780, 3788, 3795, 3802, 3800])
print("收盘价数组：", close_arr)

# 整体运算（所有价格+10，向量化特性）
new_price = close_arr + 10
print("加价后：", new_price)
