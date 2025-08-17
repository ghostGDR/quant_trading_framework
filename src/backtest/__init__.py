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
        self.results = strategy(self.data)

    def plot_results(self):
        """绘制回测结果"""
        if self.results is not None:
            (1 + self.results).cumprod().plot()
            plt.title('Cumulative Returns')
            plt.show()
        else:
            print("No results to plot.")

def example_strategy(data):
    """示例策略：简单的移动平均交叉策略"""
    short_window = 20
    long_window = 50

    signals = pd.DataFrame(index=data.index)
    signals['price'] = data
    signals['short_mavg'] = data.rolling(window=short_window, min_periods=1).mean()
    signals['long_mavg'] = data.rolling(window=long_window, min_periods=1).mean()

    # 生成信号
    signals['signal'] = 0
    signals['signal'][short_window:] = np.where(signals['short_mavg'][short_window:] > signals['long_mavg'][short_window:], 1, 0)
    signals['positions'] = signals['signal'].diff()

    # 计算策略收益
    returns = signals['positions'].shift() * signals['price'].pct_change()
    return returns

if __name__ == "__main__":
    # 示例使用
    assets = ['AAPL', 'MSFT', 'GOOGL']  # 可以替换为其他资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    backtest = Backtest(assets, start_date, end_date)
    backtest.run_strategy(example_strategy)
    backtest.plot_results()