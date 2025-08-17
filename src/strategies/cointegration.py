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

    def run_strategy(self, strategy_func):
        """运行指定的策略"""
        returns = self.calculate_returns()
        self.results = strategy_func(returns)

    def plot_results(self):
        """绘制回测结果"""
        if self.results is not None:
            (1 + self.results).cumprod().plot()
            plt.title('Cumulative Returns')
            plt.show()
        else:
            print("No results to plot.")

def example_strategy(returns):
    """示例策略：简单的均值回归策略"""
    lookback = 20
    signals = returns.rolling(lookback).mean()  # 计算移动均值
    positions = (returns < signals).astype(int) - (returns > signals).astype(int)  # 生成信号
    daily_returns = positions.shift() * returns  # 计算每日收益
    return daily_returns.sum(axis=1)  # 返回总收益

if __name__ == "__main__":
    # 设置资产和日期范围
    assets = ['AAPL', 'MSFT', 'GOOGL']  # 示例资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    # 创建回测实例
    backtest = Backtest(assets, start_date, end_date)

    # 运行策略
    backtest.run_strategy(example_strategy)

    # 绘制结果
    backtest.plot_results()