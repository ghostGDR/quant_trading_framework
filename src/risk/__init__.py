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
        """Fetch historical data from yfinance."""
        data = yf.download(self.assets, start=self.start_date, end=self.end_date)
        return data['Close']

    def calculate_returns(self):
        """Calculate daily returns."""
        returns = self.data.pct_change().dropna()
        return returns

    def run_strategy(self, strategy):
        """Run the specified trading strategy."""
        returns = self.calculate_returns()
        signals = strategy(returns)
        self.evaluate_strategy(signals, returns)

    def evaluate_strategy(self, signals, returns):
        """Evaluate the performance of the strategy."""
        # Calculate strategy returns
        strategy_returns = signals.shift(1) * returns  # Shift signals to avoid lookahead bias
        cumulative_returns = (1 + strategy_returns).cumprod() - 1

        # Plot results
        plt.figure(figsize=(12, 6))
        plt.plot(cumulative_returns, label='Strategy Returns')
        plt.plot((1 + returns.mean(axis=1)).cumprod() - 1, label='Benchmark Returns', linestyle='--')
        plt.title('Strategy vs Benchmark Returns')
        plt.legend()
        plt.show()

def example_strategy(returns):
    """Example trading strategy: Simple Moving Average Crossover."""
    short_window = 20
    long_window = 50

    signals = pd.DataFrame(index=returns.index)
    signals['signal'] = 0.0

    # Create short simple moving average
    signals['short_mavg'] = returns.rolling(window=short_window, min_periods=1).mean()

    # Create long simple moving average
    signals['long_mavg'] = returns.rolling(window=long_window, min_periods=1).mean()

    # Create signals
    signals['signal'][short_window:] = np.where(signals['short_mavg'][short_window:] > signals['long_mavg'][short_window:], 1.0, 0.0)

    return signals['signal']

if __name__ == "__main__":
    # Define assets and date range
    assets = ['AAPL', 'MSFT', 'GOOGL']  # Example assets
    start_date = '2020-01-01'
    end_date = '2023-01-01'

    # Initialize backtest
    backtest = Backtest(assets, start_date, end_date)

    # Run the example strategy
    backtest.run_strategy(example_strategy)