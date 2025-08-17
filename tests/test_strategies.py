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
        close = data['Close']
        close = close.dropna(how='all')  # 删除全为NaN的行
        return close

    def run_strategy(self, strategy):
        """运行指定策略"""
        signals = strategy.generate_signals(self.data)
        self.execute_strategy(signals)

    def execute_strategy(self, signals):
        """执行策略并计算绩效"""
        returns = self.data.pct_change().shift(-1)
        # 对齐signals和returns的索引和列，去除NaN
        signals, returns = signals.align(returns, join='inner', axis=0)
        signals, returns = signals.align(returns, join='inner', axis=1)
        signals = signals.dropna()
        returns = returns.dropna()
        strategy_returns = signals * returns
        strategy_returns = strategy_returns.dropna()
        cumulative_returns = (1 + strategy_returns).cumprod() - 1

        # 绘制结果
        cumulative_returns.plot(title='Cumulative Returns')
        plt.show()

        # 打印绩效指标
        n_days = len(strategy_returns)
        for col in cumulative_returns.columns:
            total_return = cumulative_returns[col].iloc[-1]
            initial_value = (1 + strategy_returns[col]).cumprod().iloc[0]
            final_value = (1 + strategy_returns[col]).cumprod().iloc[-1]
            # Annualized return using geometric method
            if initial_value > 0 and final_value > 0:
                ann_return = (final_value / initial_value) ** (252 / n_days) - 1
            else:
                ann_return = float('nan')
            # Sharpe ratio using daily returns
            daily_mean = strategy_returns[col].mean()
            daily_std = strategy_returns[col].std()
            sharpe = np.sqrt(252) * daily_mean / daily_std if daily_std != 0 else float('nan')
            print(f"{col} Total Return: {total_return:.2%}")
            print(f"{col} Annualized Return: {ann_return:.2%}")
            print(f"{col} Sharpe Ratio: {sharpe:.2f}")

class Strategy:
    def generate_signals(self, data):
        """生成交易信号，需在子类中实现"""
        raise NotImplementedError("This method should be overridden by subclasses.")

class MeanReversionStrategy(Strategy):
    def __init__(self, lookback=20, entry_zscore=1):
        self.lookback = lookback
        self.entry_zscore = entry_zscore

    def generate_signals(self, data):
        """均值回归策略"""
        mean = data.rolling(window=self.lookback).mean()
        std = data.rolling(window=self.lookback).std()
        z_score = (data - mean) / std

        signals = np.where(z_score < -self.entry_zscore, 1, 0)  # 买入信号
        signals += np.where(z_score > self.entry_zscore, -1, 0)  # 卖出信号
        return pd.DataFrame(signals, index=data.index, columns=data.columns)

# 主程序
if __name__ == "__main__":
    tickers = ['AAPL', 'MSFT', 'GOOGL']  # 输入资产
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    backtest = Backtest(tickers, start_date, end_date)
    strategy = MeanReversionStrategy(lookback=20, entry_zscore=1)
    backtest.run_strategy(strategy)