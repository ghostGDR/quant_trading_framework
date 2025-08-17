import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib.pyplot as plt

class Backtest:
    def __init__(self, assets, start_date, end_date):
        self.assets = assets
        self.start_date = start_date
        self.end_date = end_date
        self.data = self.get_data()

    def get_data(self):
        """获取资产数据"""
        data = yf.download(self.assets, start=self.start_date, end=self.end_date)
        return data['Close']

    def calculate_returns(self):
        """计算收益率"""
        returns = self.data.pct_change().dropna()
        return returns

    def run_strategy(self, strategy):
        """运行指定策略"""
        returns = self.calculate_returns()
        return strategy(returns)

    def plot_results(self, results):
        """绘制结果"""
        (1 + results).cumprod().plot()
        plt.title('Cumulative Returns')
        plt.show()

def mean_reversion_strategy(returns):
    """均值回归策略示例"""
    lookback = 20
    signals = (returns.rolling(lookback).mean() - returns) / returns.rolling(lookback).std()
    positions = signals.apply(lambda x: 1 if x < -1 else (-1 if x > 1 else 0))
    daily_returns = positions.shift() * returns
    return daily_returns.sum(axis=1)

def momentum_strategy(returns):
    """动量策略示例"""
    lookback = 20
    signals = returns.rolling(lookback).mean()
    positions = signals.apply(lambda x: 1 if x > 0 else -1)
    daily_returns = positions.shift() * returns
    return daily_returns.sum(axis=1)

if __name__ == "__main__":
    # 设置资产和日期范围
    assets = ['AAPL', 'MSFT', 'GOOGL']  # 可以替换为其他资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    # 创建回测实例
    backtest = Backtest(assets, start_date, end_date)

    # 运行均值回归策略
    results = backtest.run_strategy(mean_reversion_strategy)
    backtest.plot_results(results)

    # 运行动量策略
    results = backtest.run_strategy(momentum_strategy)
    backtest.plot_results(results)