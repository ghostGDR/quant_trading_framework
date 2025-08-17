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
        """获取资产数据"""
        data = yf.download(self.tickers, start=self.start_date, end=self.end_date)
        return data['Close']

    def run_strategy(self, strategy):
        """运行指定的策略"""
        signals = strategy.generate_signals(self.data)
        returns = self.calculate_returns(signals)
        self.plot_results(returns)

    def calculate_returns(self, signals):
        """计算策略的收益"""
        daily_returns = self.data.pct_change()
        strategy_returns = signals.shift(1) * daily_returns
        return (1 + strategy_returns).cumprod() - 1

    def plot_results(self, returns):
        """绘制策略收益图"""
        plt.figure(figsize=(10, 6))
        plt.plot(returns, label='Strategy Returns')
        plt.title('Backtest Results')
        plt.xlabel('Date')
        plt.ylabel('Cumulative Returns')
        plt.legend()
        plt.show()


class Strategy:
    def generate_signals(self, data):
        """生成交易信号"""
        raise NotImplementedError("This method should be overridden by subclasses")


class MeanReversionStrategy(Strategy):
    def __init__(self, lookback=20, entry_zscore=1):
        self.lookback = lookback
        self.entry_zscore = entry_zscore

    def generate_signals(self, data):
        """生成均值回归策略信号"""
        mean = data.rolling(window=self.lookback).mean()
        std = data.rolling(window=self.lookback).std()
        zscore = (data - mean) / std

        signals = pd.DataFrame(index=data.index, columns=data.columns)
        signals[zscore < -self.entry_zscore] = 1  # Long signal
        signals[zscore > self.entry_zscore] = -1  # Short signal
        signals.fillna(0, inplace=True)
        return signals


# 主程序
if __name__ == "__main__":
    tickers = ['AAPL', 'MSFT', 'GOOGL']  # 输入资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    backtest = Backtest(tickers, start_date, end_date)
    strategy = MeanReversionStrategy(lookback=20, entry_zscore=1)
    backtest.run_strategy(strategy)