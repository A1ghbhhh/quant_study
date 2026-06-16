import tushare as ts

# 替换成你自己的token
ts.set_token("d03195d4bc4cfda393e9067fa824bb934ed2bb7e249db2b88ea10db5")
pro = ts.pro_api()

# 拉取A股日线数据（示例：贵州茅台）
df = pro.daily(ts_code="600519.SH", start_date="20260101", end_date="20260611")
# 时间排序
df = df.sort_values("trade_date")
print(df.head())  # 打印前5行
