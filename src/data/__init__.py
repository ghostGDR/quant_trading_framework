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

    def get_data(self):
        """获取资产数据"""
        data = yf.download(self.assets, start=self.start_date, end=self.end_date)
        return data['Close']

    def calculate_returns(self):
        """计算每日收益率"""
        returns = self.data.pct_change().dropna()
        return returns

    def run_strategy(self, strategy):
        """运行指定策略"""
        returns = self.calculate_returns()
        return strategy(returns)

    def plot_results(self, results):
        """绘制回测结果"""
        (1 + results).cumprod().plot()
        plt.title('Cumulative Returns')
        plt.show()

def mean_reversion_strategy(returns):
    """均值回归策略示例"""
    lookback = 20
    signals = pd.DataFrame(index=returns.index, columns=returns.columns)

    for asset in returns.columns:
        rolling_mean = returns[asset].rolling(window=lookback).mean()
        rolling_std = returns[asset].rolling(window=lookback).std()
        z_score = (returns[asset] - rolling_mean) / rolling_std

        # 生成信号
        signals[asset] = np.where(z_score < -1, 1, 0)  # Long
        signals[asset] = np.where(z_score > 1, -1, signals[asset])  # Short

    # 计算策略收益
    strategy_returns = (signals.shift() * returns).sum(axis=1)
    return strategy_returns

if __name__ == "__main__":
    # 设置资产和日期范围
    assets = ['AAPL', 'MSFT', 'GOOGL']  # 示例资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    # 创建回测实例
    backtest = Backtest(assets, start_date, end_date)

    # 运行均值回归策略
    results = backtest.run_strategy(mean_reversion_strategy)

    # 绘制结果
    backtest.plot_results(results)