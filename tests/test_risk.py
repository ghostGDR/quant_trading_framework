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
        signals = strategy_func(returns)
        self.evaluate_strategy(signals, returns)

    def evaluate_strategy(self, signals, returns):
        """评估策略表现"""
        # 计算策略收益
        strategy_returns = signals.shift(1) * returns  # 使用前一天的信号
        cumulative_returns = (1 + strategy_returns).cumprod() - 1

        # 绘制结果
        plt.figure(figsize=(10, 6))
        plt.plot(cumulative_returns, label='Strategy Returns')
        plt.plot((1 + returns).cumprod() - 1, label='Market Returns', alpha=0.5)
        plt.title('Strategy vs Market Returns')
        plt.legend()
        plt.show()

def example_strategy(returns):
    """示例策略：简单的移动平均交叉策略"""
    short_window = 5
    long_window = 20

    signals = pd.DataFrame(index=returns.index)
    for col in returns.columns:
        short_mavg = returns[col].rolling(window=short_window).mean()
        long_mavg = returns[col].rolling(window=long_window).mean()
        signal = pd.Series(0.0, index=returns.index)
        signal[short_window:] = np.where(short_mavg[short_window:] > long_mavg[short_window:], 1.0, 0.0)
        signals[col] = signal
    return signals

if __name__ == "__main__":
    # 示例用法
    assets = ['AAPL', 'MSFT', 'GOOGL']  # 输入资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    backtest = Backtest(assets, start_date, end_date)
    backtest.run_strategy(example_strategy)