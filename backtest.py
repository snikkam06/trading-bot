from lumibot.backtesting import YahooDataBacktesting
from strategy import MomentumStrategy
from datetime import datetime

# Define backtest parameters
start_date = datetime(2023, 11, 1)
end_date = datetime(2023, 12, 1)

# Run Backtest
# Passing positional arguments as requested by the error message:
# datasource_class, backtesting_start, backtesting_end

backtest_results = MomentumStrategy.backtest(
    YahooDataBacktesting,
    start_date,
    end_date,
    benchmark_asset="SPY",
    buy_trading_fees=[0.0],
    sell_trading_fees=[0.0],
    # budget=100000 
)
