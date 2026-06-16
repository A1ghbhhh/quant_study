# 列表：存储多个合约代码
symbol_list = ["rb2510", "cu2510", "au2510"]
print("所有合约", symbol_list[0])  # 取第一个元素

# 字典：单根K线数据（职场最常用格式）
kline = {
    "time": "2026-06-11 09:00:00",
    "open": 3790,
    "high": 3810,
    "low": 3785,
    "close": 3800
}
print("收盘价", kline["close"])
