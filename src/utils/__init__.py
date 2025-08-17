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

def example_strategy(returns):
    """示例策略：简单的均值回归策略"""
    # 计算移动平均和标准差
    ma = returns.rolling(window=20).mean()
    std = returns.rolling(window=20).std()

    # 计算Z-score
    z_score = (returns - ma) / std

    # 生成信号
    long_signal = z_score < -1
    short_signal = z_score > 1

    positions = np.zeros(returns.shape)
    positions[long_signal] = 1
    positions[short_signal] = -1

    # 计算策略收益
    strategy_returns = pd.DataFrame(positions, index=returns.index, columns=returns.columns) * returns
    return strategy_returns.sum(axis=1)

if __name__ == "__main__":
    # 设置资产和日期范围
    assets = ['AAPL', 'MSFT', 'GOOGL']  # 可以替换为其他资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    # 创建回测实例
    backtest = Backtest(assets, start_date, end_date)

    # 运行策略
    backtest.run_strategy(example_strategy)

    # 绘制结果
    backtest.plot_results()