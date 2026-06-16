import pandas as pd
from sqlalchemy import create_engine

# 1. 连接本地SQLite数据库（文件形式，存放在当前文件夹）
engine = create_engine("sqlite:///market_data.db")

# 2. 模拟行情数据
data = {
    "time": ["2026-06-11 09:00", "2026-06-11 09:05"],
    "close": [3792, 3798]
}
df = pd.DataFrame(data)

# 3. 写入数据库（表名：kline_data）
df.to_sql(name="kline_data", con=engine, if_exists="replace", index=False)

# 4. 从数据库读取数据
df_read = pd.read_sql("SELECT * FROM kline_data", con=engine)
print("从数据库读取的数据：\n", df_read)
