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
    """均值回归策略示例"""
    lookback = 20
    signals = pd.DataFrame(index=returns.index, columns=returns.columns)

    for asset in returns.columns:
        signals[asset] = (returns[asset].rolling(lookback).mean() - returns[asset]) / returns[asset].rolling(lookback).std()

    positions = signals.apply(lambda x: np.where(x < -1, 1, np.where(x > 1, -1, 0)))
    daily_returns = (positions.shift() * returns).sum(axis=1)
    return daily_returns

# 示例用法
if __name__ == "__main__":
    assets = ['AAPL', 'MSFT', 'GOOGL']  # 输入资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    backtest = Backtest(assets, start_date, end_date)
    backtest.run_strategy(mean_reversion_strategy)
    backtest.plot_results()