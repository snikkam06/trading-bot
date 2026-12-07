from lumibot.brokers import Alpaca
from lumibot.traders import Trader
from strategy import MomentumStrategy
import os

# Load credentials from environment or user input
API_KEY = os.getenv("ALPACA_API_KEY")
API_SECRET = os.getenv("ALPACA_API_SECRET")
BASE_URL = "https://paper-api.alpaca.markets/v2"

if not API_KEY or not API_SECRET:
    print("Please set ALPACA_API_KEY and ALPACA_API_SECRET environment variables.")
    # For demo purposes, we exit if not found
    exit(1)

# Configure Broker
alpaca_config = {
    "API_KEY": API_KEY,
    "API_SECRET": API_SECRET,
    "PAPER": True
}

broker = Alpaca(alpaca_config)

# Initialize Strategy
strategy = MomentumStrategy(broker=broker)

# Initialize Trader
trader = Trader()
trader.add_strategy(strategy)

# Run
print("Starting Trading Bot on Alpaca Paper Trading...")
trader.run_all()
