"""
股票价格预测与技术分析系统
使用LSTM深度学习模型预测股票价格，并结合技术分析指标进行综合分析
"""

# ==========================
# 导入必要的库
# ==========================
import pandas as pd          # 数据处理库，用于数据框操作和分析
import numpy as np           # 数值计算库，用于数组和矩阵运算
import matplotlib            # 绘图库
matplotlib.use('Agg')        # 使用非交互式后端，避免显示窗口导致程序崩溃
import matplotlib.pyplot as plt  # 绘图接口，用于创建图表
import datetime              # 日期时间处理库
from sklearn.preprocessing import MinMaxScaler  # 数据标准化工具，将数据缩放到指定范围
from tensorflow.keras.models import Sequential   # Keras顺序模型，用于构建神经网络
from tensorflow.keras.layers import LSTM, Dense, Dropout  # LSTM层、全连接层和Dropout层
import warnings              # 警告处理库
import os                    # 操作系统接口库

# 禁用代理设置，避免网络请求时出现代理错误
os.environ['HTTP_PROXY'] = ''    # 清空HTTP代理环境变量
os.environ['HTTPS_PROXY'] = ''  # 清空HTTPS代理环境变量

# 忽略警告信息，保持输出整洁
warnings.filterwarnings('ignore')


# ==========================
# 1. 数据获取模块
# ==========================
def get_stock_data(stock_code='300308.SZ', period='2y', use_mock_data=False):
    """
    获取股票历史数据
    
    参数说明:
    - stock_code: 股票代码，默认为中际旭创(300308.SZ)
    - period: 数据时间范围，默认为2年
    - use_mock_data: 是否使用模拟数据，默认为False
    
    返回值:
    - df: 包含股票数据的DataFrame，包含Open(开盘价)、Close(收盘价)、High(最高价)、Low(最低价)、Volume(成交量)
    
    数据获取策略:
    1. 首先尝试使用yfinance库获取数据
    2. 如果yfinance失败，尝试使用akshare库获取A股数据
    3. 如果都失败，则使用模拟数据进行演示
    """
    # 如果用户指定使用模拟数据，直接生成模拟数据
    if use_mock_data:
        print("使用模拟数据进行演示...")
        return generate_mock_data(period)
    
    try:
        # 尝试使用yfinance库获取股票数据
        import yfinance as yf
        print(f"正在通过 yfinance 获取 {stock_code} 数据...")
        
        # 下载指定股票代码和时间段的数据
        # period参数: '1d'=1天, '5d'=5天, '1mo'=1月, '3mo'=3月, '6mo'=6月, '1y'=1年, '2y'=2年, '5y'=5年, '10y'=10年, 'ytd'=年初至今, 'max'=最大可用数据
        df = yf.download(stock_code, period=period)
        
        # 检查获取的数据是否为空
        if df.empty:
            raise Exception("Data empty")
        
        # yfinance返回的列名是MultiIndex格式，需要简化为单层索引
        # 例如: ('Close', '300308.SZ') -> 'Close'
        df.columns = [col[0] for col in df.columns]
        
        # 设置索引名称为'Date'
        df.index.name = 'Date'
        
        return df
        
    except Exception as e:
        # 如果yfinance失败，尝试使用akshare库
        print(f"yfinance 失败: {e}, 尝试使用 akshare...")
        try:
            import akshare as ak
            import requests
            
            # 创建无代理的session对象，避免代理问题
            session = requests.Session()
            session.proxies = {'http': None, 'https': None}
            
            # 使用akshare获取A股日线行情数据
            # symbol: 股票代码(不带后缀)
            # period: 时间周期(daily=日线)
            # start_date: 开始日期(格式: YYYYMMDD)
            # end_date: 结束日期(空字符串表示最新)
            stock_zh_a_hist_df = ak.stock_zh_a_hist(
                symbol="300308", 
                period="daily", 
                start_date="20220101", 
                end_date=""
            )
            
            # 检查akshare是否返回了数据
            if stock_zh_a_hist_df.empty:
                raise Exception("akshare 返回空数据")
            
            # 将中文列名重命名为英文，保持数据格式统一
            df = stock_zh_a_hist_df.rename(columns={
                "日期": "Date",      # 日期
                "开盘": "Open",      # 开盘价
                "收盘": "Close",     # 收盘价
                "最高": "High",      # 最高价
                "最低": "Low",       # 最低价
                "成交量": "Volume"   # 成交量
            })
            
            # 将日期列转换为datetime格式
            df['Date'] = pd.to_datetime(df['Date'])
            
            # 将日期列设置为索引
            df.set_index('Date', inplace=True)
            
            # 确保数值列的数据类型正确
            # errors='coerce'表示无法转换的值设为NaN
            for col in ['Open', 'Close', 'High', 'Low', 'Volume']:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            return df
            
        except Exception as e2:
            # 如果akshare也失败，使用模拟数据
            print(f"akshare 失败: {e2}")
            print("使用模拟数据...")
            return generate_mock_data(period)


def generate_mock_data(period='2y'):
    """
    生成模拟股票数据用于演示
    
    参数说明:
    - period: 数据时间范围，默认为2年
    
    返回值:
    - df: 包含模拟股票数据的DataFrame
    
    模拟数据特点:
    - 使用随机游走模型模拟价格走势
    - 生成符合真实股票特征的OHLC数据
    - 只包含工作日数据
    """
    import random
    
    # 根据时间范围确定天数
    days = 730 if period == '2y' else 365
    
    # 生成日期范围，从当前日期往前推指定天数
    dates = pd.date_range(end=datetime.datetime.now(), periods=days, freq='D')
    
    # 只保留工作日(周一到周五)，排除周末
    # dayofweek: 0=周一, 1=周二, 2=周三, 3=周四, 4=周五, 5=周六, 6=周日
    dates = dates[dates.dayofweek < 5]
    
    # 模拟价格走势(使用随机游走模型)
    np.random.seed(42)  # 设置随机种子，确保结果可重现
    
    # 生成日收益率: 均值0.001(0.1%)，标准差0.02(2%)
    # 正态分布模拟真实股票的收益率特征
    returns = np.random.normal(0.001, 0.02, len(dates))
    
    # 计算累计价格: 初始价格100元，按收益率复利增长
    # cumprod()计算累计乘积
    prices = 100 * np.cumprod(1 + returns)
    
    # 生成OHLC(开盘价、最高价、最低价、收盘价)数据
    data = []
    for i, price in enumerate(prices):
        # 最高价: 收盘价 + 随机波动(0-1%)
        high = price * (1 + abs(np.random.normal(0, 0.01)))
        
        # 最低价: 收盘价 - 随机波动(0-1%)
        low = price * (1 - abs(np.random.normal(0, 0.01)))
        
        # 开盘价: 收盘价 + 小幅随机波动(±0.5%)
        open_price = price * (1 + np.random.normal(0, 0.005))
        
        # 收盘价: 当天的最终价格
        close = price
        
        # 成交量: 随机生成100万到500万之间的整数
        volume = np.random.randint(1000000, 5000000)
        
        # 将当天的OHLCV数据添加到列表
        data.append([open_price, close, high, low, volume])
    
    # 创建DataFrame，设置索引和列名
    df = pd.DataFrame(data, index=dates, columns=['Open', 'Close', 'High', 'Low', 'Volume'])
    df.index.name = 'Date'
    
    return df


# ==========================
# 2. 技术分析指标计算模块
# ==========================
def add_technical_indicators(df):
    """
    添加常用技术分析指标到数据框
    
    参数说明:
    - df: 包含股票原始数据的DataFrame
    
    返回值:
    - df: 添加了技术指标的DataFrame
    
    技术指标说明:
    1. MA(移动平均线): 平滑价格波动，识别趋势方向
    2. MACD(指数平滑异同移动平均线): 判断买卖信号和趋势强度
    3. RSI(相对强弱指标): 判断超买超卖状态
    """
    
    # ========== 移动平均线(MA) ==========
    # MA5: 5日移动平均线，反映短期趋势
    # rolling(window=5): 计算滚动窗口为5天的统计量
    # mean(): 计算平均值
    df['MA5'] = df['Close'].rolling(window=5).mean()
    
    # MA20: 20日移动平均线，反映中期趋势
    df['MA20'] = df['Close'].rolling(window=20).mean()
    
    # MA60: 60日移动平均线，反映长期趋势
    df['MA60'] = df['Close'].rolling(window=60).mean()
    
    # ========== MACD(指数平滑异同移动平均线) ==========
    # MACD由三部分组成: DIF线(DEA)、MACD线、信号线
    
    # 计算快速指数移动平均线(12日)
    # ewm(): 指数加权函数
    # span=12: 时间跨度为12天
    # adjust=False: 使用递归计算方式
    exp1 = df['Close'].ewm(span=12, adjust=False).mean()
    
    # 计算慢速指数移动平均线(26日)
    exp2 = df['Close'].ewm(span=26, adjust=False).mean()
    
    # DIF线(DEA): 快线减去慢线
    # 当DIF>0时，表示短期趋势向上；DIF<0时，表示短期趋势向下
    df['MACD'] = exp1 - exp2
    
    # 信号线: 对DIF线进行9日指数平滑
    # 信号线用于平滑DIF线的波动，减少误判
    df['Signal_Line'] = df['MACD'].ewm(span=9, adjust=False).mean()
    
    # ========== RSI(相对强弱指标) ==========
    # RSI用于衡量价格上涨和下跌的相对强度
    # RSI范围: 0-100
    # RSI>70: 超买，可能回调
    # RSI<30: 超卖，可能反弹
    
    # 计算价格变化量
    # diff(): 计算当前值与前一个值的差值
    delta = df['Close'].diff()
    
    # 计算上涨幅度: 只保留正的差值，负值设为0
    # where(condition, x): 满足条件时取x，否则取原值
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    
    # 计算下跌幅度: 只保留负的差值的绝对值，正值设为0
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    
    # 计算相对强度(RS): 平均上涨幅度 / 平均下跌幅度
    rs = gain / loss
    
    # 计算RSI: 100 - (100 / (1 + RS))
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # 删除包含NaN值的行
    # 计算技术指标时，前面的数据因为窗口不足会产生NaN
    return df.dropna()


# ==========================
# 3. LSTM预测模型构建模块
# ==========================
def prepare_lstm_data(data, feature='Close', look_back=60):
    """
    准备LSTM模型的输入数据
    
    参数说明:
    - data: 原始数据DataFrame
    - feature: 要预测的特征列，默认为收盘价
    - look_back: 时间步长，即用多少天的历史数据来预测下一天，默认为60天
    
    返回值:
    - X: LSTM输入数据，三维数组 [样本数, 时间步长, 特征数]
    - y: LSTM目标数据，一维数组
    - scaler: 数据标准化器，用于后续反标准化
    
    数据预处理步骤:
    1. 数据标准化: 将数据缩放到[0,1]范围，提高模型训练效果
    2. 构建时间序列: 将连续的数据转换为监督学习格式
    3. 调整数据形状: 满足LSTM的三维输入要求
    """
    
    # ========== 数据标准化 ==========
    # MinMaxScaler将数据线性缩放到指定范围
    # feature_range=(0, 1): 将数据缩放到[0,1]区间
    # 标准化的目的是消除不同量纲的影响，加速模型收敛
    scaler = MinMaxScaler(feature_range=(0, 1))
    
    # fit_transform(): 先拟合数据(计算最大值最小值)，然后进行转换
    # data[[feature]].values: 提取指定列的值，转换为numpy数组
    scaled_data = scaler.fit_transform(data[[feature]].values)
    
    # ========== 构建时间序列数据 ==========
    X, y = [], []
    
    # 遍历数据，构建训练样本
    # 从第look_back天开始，因为前look_back天没有足够的历史数据
    for i in range(look_back, len(scaled_data)):
        # X: 输入特征，包含前look_back天的数据
        # 例如: i=60时，X包含第0-59天的数据
        X.append(scaled_data[i-look_back:i, 0])
        
        # y: 目标值，第i天的数据
        # 例如: i=60时，y是第60天的数据
        y.append(scaled_data[i, 0])
    
    # 将列表转换为numpy数组，提高计算效率
    X, y = np.array(X), np.array(y)
    
    # ========== 调整数据形状 ==========
    # LSTM需要三维输入: [样本数(samples), 时间步长(time steps), 特征数(features)]
    # X.shape[0]: 样本数
    # X.shape[1]: 时间步长(look_back)
    # 1: 特征数(只有收盘价这一个特征)
    X = np.reshape(X, (X.shape[0], X.shape[1], 1))
    
    return X, y, scaler


def build_and_train_model(X_train, y_train):
    """
    构建并训练LSTM模型
    
    参数说明:
    - X_train: 训练集输入数据
    - y_train: 训练集目标数据
    
    返回值:
    - model: 训练好的LSTM模型
    
    模型架构:
    1. 第一层LSTM: 50个神经元，返回序列，用于提取时间序列特征
    2. Dropout层: 防止过拟合
    3. 第二层LSTM: 50个神经元，不返回序列，用于进一步提取特征
    4. Dropout层: 防止过拟合
    5. 全连接层: 25个神经元，ReLU激活函数
    6. 输出层: 1个神经元，输出预测值
    
    训练参数:
    - 优化器: Adam(自适应学习率优化算法)
    - 损失函数: 均方误差(MSE)
    - 批次大小: 32
    - 训练轮数: 10
    """
    
    # ========== 构建模型架构 ==========
    # Sequential(): 顺序模型，层与层之间线性连接
    model = Sequential([
        # 第一层LSTM
        # units=50: LSTM层有50个神经元
        # return_sequences=True: 返回所有时间步的输出(用于下一层LSTM)
        # input_shape: 输入形状 [时间步长, 特征数]
        LSTM(units=50, return_sequences=True, input_shape=(X_train.shape[1], 1)),
        
        # Dropout层: 随机丢弃20%的神经元，防止过拟合
        Dropout(0.2),
        
        # 第二层LSTM
        # return_sequences=False: 只返回最后一个时间步的输出
        LSTM(units=50, return_sequences=False),
        
        # Dropout层: 随机丢弃20%的神经元
        Dropout(0.2),
        
        # 全连接层(Dense层)
        # units=25: 25个神经元
        # activation='relu': ReLU激活函数，解决梯度消失问题
        Dense(units=25, activation='relu'),
        
        # 输出层
        # units=1: 1个神经元，输出预测的股票价格
        Dense(units=1)
    ])
    
    # ========== 编译模型 ==========
    # optimizer='adam': Adam优化器，自适应学习率，收敛速度快
    # loss='mean_squared_error': 均方误差损失函数，适合回归问题
    model.compile(optimizer='adam', loss='mean_squared_error')
    
    # ========== 训练模型 ==========
    # fit(): 训练模型
    # X_train, y_train: 训练数据和标签
    # batch_size=32: 每次训练使用32个样本
    # epochs=10: 训练10轮(遍历整个训练集10次)
    # verbose=1: 显示训练进度条
    model.fit(X_train, y_train, batch_size=32, epochs=10, verbose=1)
    
    return model


# ==========================
# 4. 主程序执行模块
# ==========================
def main():
    """
    主程序函数，协调整个分析流程
    
    执行步骤:
    1. 获取股票数据
    2. 计算技术指标
    3. 可视化技术分析结果
    4. 构建LSTM模型进行预测
    5. 可视化预测结果
    """
    
    # ========== 步骤1: 获取数据 ==========
    print("正在获取中际旭创 (300308.SZ) 数据...")
    
    # 获取2年的股票数据
    df = get_stock_data(period='2y')
    
    # 打印数据形状信息
    print(f"数据获取成功，形状: {df.shape}")
    # 形状格式: (行数, 列数)，例如 (500, 5) 表示500天数据，5个特征
    
    # ========== 步骤2: 计算技术指标 ==========
    print("计算技术指标...")
    
    # 添加MA、MACD、RSI等技术指标
    df_tech = add_technical_indicators(df)
    
    # ========== 步骤3: 可视化技术分析结果 ==========
    # 创建图表，设置大小为14x7英寸
    plt.figure(figsize=(14, 7))
    
    # 绘制收盘价曲线
    plt.plot(df_tech.index, df_tech['Close'], label='Close Price')
    
    # 绘制20日移动平均线，使用虚线
    plt.plot(df_tech.index, df_tech['MA20'], label='MA20', linestyle='--')
    
    # 绘制60日移动平均线，使用虚线
    plt.plot(df_tech.index, df_tech['MA60'], label='MA60', linestyle='--')
    
    # 设置图表标题和坐标轴标签
    plt.title('Zhongji Innolight (300308.SZ) Price & Moving Averages')
    plt.xlabel('Date')  # x轴标签: 日期
    plt.ylabel('Price (CNY)')  # y轴标签: 价格(人民币)
    
    # 显示图例和网格
    plt.legend()  # 显示图例
    plt.grid(True)  # 显示网格线
    
    # 保存图表为PNG文件
    plt.savefig('price_analysis.png', dpi=150, bbox_inches='tight')
    print("图表已保存为 price_analysis.png")
    
    # 关闭图表，释放内存
    plt.close()
    
    # ========== 步骤4: LSTM预测演示 ==========
    print("正在准备 LSTM 数据...")
    
    # 只取收盘价数据进行预测
    train_data = df_tech[['Close']]
    
    # 划分训练集和测试集
    look_back = 60  # 时间步长: 用60天的历史数据预测下一天
    
    # 确保有足够的数据进行训练和测试
    # 至少需要 look_back * 2 个数据点
    min_data_points = look_back * 2
    if len(train_data) < min_data_points:
        raise Exception(f"数据不足，至少需要 {min_data_points} 天的数据，当前只有 {len(train_data)} 天")
    
    # 训练集: 除了最后 look_back 天的所有数据
    training_set = train_data[:-look_back].values
    
    # 测试集: 最后 look_back 天的数据
    test_set = train_data[-look_back:].values
    
    # ========== 数据标准化 ==========
    # 创建标准化器，将数据缩放到[0,1]范围
    scaler = MinMaxScaler(feature_range=(0, 1))
    
    # 对训练集进行拟合和转换
    training_scaled = scaler.fit_transform(training_set)
    
    # ========== 准备训练数据 ==========
    X_train, y_train = [], []
    
    # 构建训练样本
    for i in range(look_back, len(training_scaled)):
        # 输入: 前60天的收盘价
        X_train.append(training_scaled[i-look_back:i, 0])
        
        # 目标: 第61天的收盘价
        y_train.append(training_scaled[i, 0])
    
    # 转换为numpy数组
    X_train, y_train = np.array(X_train), np.array(y_train)
    
    # 调整数据形状为三维 [样本数, 时间步长, 特征数]
    X_train = np.reshape(X_train, (X_train.shape[0], X_train.shape[1], 1))
    
    # ========== 训练模型 ==========
    print("正在训练 LSTM 模型 (这可能需要几分钟)...")
    
    # 构建并训练LSTM模型
    model = build_and_train_model(X_train, y_train)
    
    # ========== 进行预测 ==========
    print("正在进行预测...")
    
    # 使用训练集的最后 look_back 个数据点作为输入，预测下一个值
    # 这样可以避免测试集数据不足的问题
    inputs = training_scaled[-look_back:].reshape(1, look_back, 1)
    
    # 使用模型进行预测
    predicted_prices = model.predict(inputs)
    
    # 将预测结果反标准化，恢复到原始价格范围
    predicted_prices = scaler.inverse_transform(predicted_prices)
    
    # 获取对应的真实价格用于对比
    # 使用训练集的最后几个数据点
    real_prices = training_set[-look_back:]
    dates = df_tech.index[-len(real_prices):]
    
    # 为了可视化，我们生成一系列预测值
    # 使用滚动预测的方式
    print("生成滚动预测...")
    predicted_sequence = []
    test_window = training_scaled[-look_back:].copy()
    
    for i in range(min(30, len(test_set))):  # 预测未来30天或测试集长度
        # 预测下一个值
        next_pred = model.predict(test_window.reshape(1, look_back, 1), verbose=0)
        predicted_sequence.append(next_pred[0, 0])
        
        # 更新窗口：移除第一个值，添加预测值
        test_window = np.roll(test_window, -1)
        test_window[-1] = next_pred[0, 0]
    
    # 反标准化预测序列
    predicted_sequence = np.array(predicted_sequence).reshape(-1, 1)
    predicted_sequence = scaler.inverse_transform(predicted_sequence)
    
    # 生成预测日期
    last_date = df_tech.index[-1]
    pred_dates = pd.date_range(start=last_date, periods=len(predicted_sequence)+1, freq='B')[1:]  # B表示工作日
    
    # ========== 可视化预测结果 ==========
    # 创建图表
    plt.figure(figsize=(14, 5))
    
    # 绘制历史价格曲线(蓝色)
    # 显示最近的100个数据点
    recent_data = df_tech[['Close']].tail(100)
    plt.plot(recent_data.index, recent_data['Close'], color='blue', label='Historical Price')
    
    # 绘制预测价格曲线(红色)
    plt.plot(pred_dates, predicted_sequence, color='red', label='Predicted Price (LSTM)', marker='o')
    
    # 设置图表标题和坐标轴标签
    plt.title('Zhongji Innolight Stock Price Prediction (LSTM)')
    plt.xlabel('Date')
    plt.ylabel('Price (CNY)')
    
    # 显示图例和网格
    plt.legend()
    plt.grid(True)
    
    # 保存图表
    plt.savefig('lstm_prediction.png', dpi=150, bbox_inches='tight')
    print("图表已保存为 lstm_prediction.png")
    
    # 关闭图表
    plt.close()
    
    # ========== 输出总结信息 ==========
    print("分析完成。请注意：LSTM预测仅基于历史价格模式，未考虑基本面突发变化。")
    print("生成的文件:")
    print("  - price_analysis.png: 技术分析图表")
    print("  - lstm_prediction.png: LSTM预测结果图表")


# ==========================
# 程序入口
# ==========================
if __name__ == "__main__":
    """
    程序入口点
    
    __name__ == "__main__" 的作用:
    - 当直接运行此脚本时，__name__的值为"__main__"
    - 当被其他脚本导入时，__name__的值为模块名
    - 这样可以避免在被导入时自动执行main()函数
    """
    # 调用主函数
    main()