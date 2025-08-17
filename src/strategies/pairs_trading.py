import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib.pyplot as plt
from statsmodels import api as sm

class Backtest:
    def __init__(self, assets, start_date, end_date):
        self.assets = assets
        self.start_date = start_date
        self.end_date = end_date
        self.data = self.get_data()
        self.results = None

    def get_data(self):
        """从yfinance获取资产数据"""
        data = yf.download(self.assets, start=self.start_date, end=self.end_date)
        return data['Close']

    def calculate_returns(self):
        """计算每日收益率"""
        returns = self.data.pct_change().dropna()
        return returns

    def run_strategy(self, strategy):
        """运行指定的策略"""
        returns = self.calculate_returns()
        self.results = strategy(returns)

    def plot_results(self):
        """绘制回测结果"""
        if self.results is not None:
            (1 + self.results).cumprod().plot()
            plt.title('Cumulative Returns')
            plt.show()
        else:
            print("No results to plot.")

def mean_reversion_strategy(returns):
    """示例均值回归策略"""
    lookback = 20
    signals = (returns.rolling(lookback).mean() - returns) / returns.rolling(lookback).std()
    positions = signals.apply(lambda x: 1 if x < -1 else (-1 if x > 1 else 0))
    daily_returns = positions.shift() * returns
    return daily_returns.sum(axis=1)

def momentum_strategy(returns):
    """示例动量策略"""
    lookback = 20
    signals = returns.rolling(lookback).mean()
    positions = signals.apply(lambda x: 1 if x > 0 else -1)
    daily_returns = positions.shift() * returns
    return daily_returns.sum(axis=1)

# 使用示例
if __name__ == "__main__":
    assets = ['AAPL', 'MSFT', 'GOOGL']  # 可以替换为任何资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    backtest = Backtest(assets, start_date, end_date)

    # 运行均值回归策略
    backtest.run_strategy(mean_reversion_strategy)
    backtest.plot_results()

    # 运行动量策略
    backtest.run_strategy(momentum_strategy)
    backtest.plot_results()