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
        """Bollinger Bands Strategy"""
        rolling_mean = self.data.rolling(window).mean()
        rolling_std = self.data.rolling(window).std()
        upper_band = rolling_mean + (rolling_std * num_std)
        lower_band = rolling_mean - (rolling_std * num_std)

        signals = pd.DataFrame(index=self.data.index)
        signals['price'] = self.data
        signals['long_entry'] = self.data < lower_band
        signals['long_exit'] = self.data > rolling_mean
        signals['short_entry'] = self.data > upper_band
        signals['short_exit'] = self.data < rolling_mean

        return signals

class Backtester:
    def __init__(self, data, signals):
        self.data = data
        self.signals = signals
        self.results = None

    def run_backtest(self):
        positions = pd.DataFrame(index=self.data.index).fillna(0)
        positions['long'] = 0
        positions['short'] = 0

        for i in range(1, len(self.data)):
            if self.signals['long_entry'].iloc[i]:
                positions['long'].iloc[i] = 1
            elif self.signals['long_exit'].iloc[i]:
                positions['long'].iloc[i] = 0

            if self.signals['short_entry'].iloc[i]:
                positions['short'].iloc[i] = -1
            elif self.signals['short_exit'].iloc[i]:
                positions['short'].iloc[i] = 0

        # 计算每日收益
        daily_returns = self.data.pct_change()
        portfolio_returns = (positions['long'].shift() * daily_returns).sum(axis=1) + (positions['short'].shift() * daily_returns).sum(axis=1)
        self.results = (1 + portfolio_returns).cumprod()

    def plot_results(self):
        plt.figure(figsize=(12, 6))
        plt.plot(self.results, label='Strategy Returns')
        plt.title('Backtest Results')
        plt.legend()
        plt.show()

# 主程序
if __name__ == "__main__":
    tickers = ['AAPL', 'MSFT']  # 可以替换为其他资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    data_handler = DataHandler(tickers, start_date, end_date)
    data = data_handler.data

    strategy = Strategy(data)
    signals = strategy.bollinger_bands()

    backtester = Backtester(data, signals)
    backtester.run_backtest()
    backtester.plot_results()