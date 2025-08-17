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

    def bollinger_bands(self, window=20, num_std=2):
        """Bollinger Bands策略"""
        rolling_mean = self.data.rolling(window).mean()
        rolling_std = self.data.rolling(window).std()
        upper_band = rolling_mean + (rolling_std * num_std)
        lower_band = rolling_mean - (rolling_std * num_std)
        return upper_band, lower_band

    def mean_reversion(self):
        """均值回归策略"""
        # 示例策略：简单的均值回归
        signals = pd.DataFrame(index=self.data.index)
        signals['signal'] = 0
        signals['signal'][1:] = np.where(self.data[1:] > self.data.shift(1), 1, -1)
        return signals

class Backtester:
    def __init__(self, data, signals):
        self.data = data
        self.signals = signals

    def run_backtest(self):
        # 计算每日收益
        self.signals['returns'] = self.data.pct_change()
        self.signals['strategy_returns'] = self.signals['signal'].shift(1) * self.signals['returns']
        self.signals['cumulative_strategy_returns'] = (1 + self.signals['strategy_returns']).cumprod()
        self.signals['cumulative_market_returns'] = (1 + self.signals['returns']).cumprod()

    def plot_results(self):
        plt.figure(figsize=(12, 6))
        plt.plot(self.signals['cumulative_strategy_returns'], label='Strategy Returns')
        plt.plot(self.signals['cumulative_market_returns'], label='Market Returns')
        plt.title('Strategy vs Market Returns')
        plt.legend()
        plt.show()

if __name__ == "__main__":
    # 用户输入
    tickers = ['AAPL', 'MSFT']  # 可以替换为其他资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    # 数据获取
    data_handler = DataHandler(tickers, start_date, end_date)
    data = data_handler.data

    # 策略实现
    strategy = Strategy(data)
    signals = strategy.mean_reversion()  # 可以替换为其他策略

    # 回测
    backtester = Backtester(data, signals)
    backtester.run_backtest()
    backtester.plot_results()