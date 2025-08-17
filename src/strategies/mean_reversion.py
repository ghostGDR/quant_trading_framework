import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm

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

    def bollinger_band_strategy(self, lookback=20, entry_zscore=1, exit_zscore=0):
        # Bollinger Band Mean Reversion Strategy
        ma = self.data.rolling(lookback).mean()
        mstd = self.data.rolling(lookback).std()
        zscore = (self.data - ma) / mstd

        long_entry = zscore < -entry_zscore
        long_exit = zscore > exit_zscore
        short_entry = zscore > entry_zscore
        short_exit = zscore < exit_zscore

        positions = pd.DataFrame(index=self.data.index, columns=self.data.columns).fillna(0)
        positions[long_entry] = 1
        positions[short_entry] = -1
        positions[long_exit] = 0
        positions[short_exit] = 0

        positions = positions.ffill().fillna(0)
        return positions

class Backtester:
    def __init__(self, data, positions):
        self.data = data
        self.positions = positions

    def run_backtest(self):
        # 计算每日收益
        daily_returns = self.data.pct_change().shift(-1)
        strategy_returns = (self.positions.shift() * daily_returns).sum(axis=1)

        # 计算累计收益
        cumulative_returns = (1 + strategy_returns).cumprod() - 1
        return cumulative_returns

def main():
    # 用户输入
    tickers = ['AAPL', 'MSFT', 'GOOGL']  # 示例资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    # 数据获取
    data_handler = DataHandler(tickers, start_date, end_date)
    data = data_handler.data

    # 策略应用
    strategy = Strategy(data)
    positions = strategy.bollinger_band_strategy()

    # 回测
    backtester = Backtester(data, positions)
    cumulative_returns = backtester.run_backtest()

    # 结果可视化
    cumulative_returns.plot(title='Cumulative Returns of Bollinger Band Strategy')
    plt.show()

if __name__ == "__main__":
    main()