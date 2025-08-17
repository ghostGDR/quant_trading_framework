import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

class DataHandler:
    def __init__(self, tickers, start_date, end_date):
        self.tickers = tickers
        self.start_date = start_date
        self.end_date = end_date
        self.data = self.get_data()

    def get_data(self):
        # 使用yfinance获取数据
        data = yf.download(self.tickers, start=self.start_date, end=self.end_date)
        return data['Close']

class Strategy:
    def __init__(self, data):
        self.data = data

    def moving_average_crossover(self, short_window=20, long_window=50):
        signals = pd.DataFrame(index=self.data.index)
        signals['price'] = self.data
        signals['short_mavg'] = self.data.rolling(window=short_window, min_periods=1).mean()
        signals['long_mavg'] = self.data.rolling(window=long_window, min_periods=1).mean()
        signals['signal'] = 0
        signals['signal'][short_window:] = np.where(signals['short_mavg'][short_window:] > signals['long_mavg'][short_window:], 1, 0)
        signals['positions'] = signals['signal'].diff()
        return signals

class Backtester:
    def __init__(self, signals, initial_capital=10000):
        self.signals = signals
        self.initial_capital = initial_capital
        self.portfolio = self.backtest()

    def backtest(self):
        # 计算投资组合的表现
        portfolio = pd.DataFrame(index=self.signals.index)
        portfolio['holdings'] = (self.signals['positions'] * self.signals['price']).cumsum()
        portfolio['cash'] = self.initial_capital - (self.signals['positions'] * self.signals['price']).cumsum()
        portfolio['total'] = portfolio['holdings'] + portfolio['cash']
        return portfolio

    def plot_results(self):
        plt.figure(figsize=(10, 5))
        plt.plot(self.portfolio['total'], label='Portfolio Value')
        plt.title('Portfolio Value Over Time')
        plt.xlabel('Date')
        plt.ylabel('Portfolio Value')
        plt.legend()
        plt.show()

# 主程序
if __name__ == "__main__":
    tickers = ['AAPL', 'MSFT', 'GOOGL']  # 可以替换为其他资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    # 数据获取
    data_handler = DataHandler(tickers, start_date, end_date)
    data = data_handler.data

    # 策略
    strategy = Strategy(data)
    signals = strategy.moving_average_crossover()

    # 回测
    backtester = Backtester(signals)
    backtester.plot_results()