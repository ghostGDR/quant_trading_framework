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
        return strategy(returns)

    def plot_results(self, results):
        """绘制回测结果"""
        (1 + results).cumprod().plot()
        plt.title('Cumulative Returns')
        plt.show()

def example_strategy(returns):
    """示例策略：简单的均值回归策略"""
    # 计算移动平均
    ma = returns.rolling(window=20).mean()
    signals = (returns < ma).astype(int) - (returns > ma).astype(int)  # 生成信号
    daily_returns = signals.shift(1) * returns  # 计算策略收益
    return daily_returns.sum(axis=1)  # 返回总收益

if __name__ == "__main__":
    assets = ['AAPL', 'MSFT', 'GOOGL']  # 输入资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    backtest = Backtest(assets, start_date, end_date)
    results = backtest.run_strategy(example_strategy)
    backtest.plot_results(results)