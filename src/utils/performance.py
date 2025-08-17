import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

class Backtest:
    def __init__(self, tickers, start_date, end_date):
        self.tickers = tickers
        self.start_date = start_date
        self.end_date = end_date
        self.data = self.get_data()

    def get_data(self):
        # 获取数据
        data = yf.download(self.tickers, start=self.start_date, end=self.end_date)
        return data['Close']

    def apply_strategy(self, strategy):
        # 应用策略
        return strategy(self.data)

    def run_backtest(self, strategy):
        # 运行回测
        returns = self.apply_strategy(strategy)
        self.plot_results(returns)

    def plot_results(self, returns):
        # 绘制结果
        (1 + returns).cumprod().plot()
        plt.title('Cumulative Returns')
        plt.xlabel('Date')
        plt.ylabel('Cumulative Returns')
        plt.show()

def mean_reversion_strategy(data):
    # 示例策略：均值回归
    lookback = 20
    signals = pd.DataFrame(index=data.index)
    signals['price'] = data.mean(axis=1)
    signals['zscore'] = (data - signals['price'].rolling(lookback).mean()) / data.rolling(lookback).std()
    
    # 生成交易信号
    signals['long'] = signals['zscore'] < -1
    signals['short'] = signals['zscore'] > 1
    signals['positions'] = 0
    signals['positions'][signals['long']] = 1
    signals['positions'][signals['short']] = -1
    signals['daily_returns'] = data.pct_change().shift(-1) * signals['positions']
    
    return signals['daily_returns'].sum(axis=1)

# 使用示例
if __name__ == "__main__":
    tickers = ['AAPL', 'MSFT', 'GOOGL']  # 可以替换为其他资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    backtest = Backtest(tickers, start_date, end_date)
    backtest.run_backtest(mean_reversion_strategy)