from lumibot.strategies.strategy import Strategy
from lumibot.entities import Asset
import pandas as pd
from ta.momentum import RSIIndicator
from ta.volume import VolumeWeightedAveragePrice

class MomentumStrategy(Strategy):
    def initialize(self, symbol: str = "SPY"):
        # Define the asset to trade and frequency
        self.symbol = symbol
        self.sleeptime = "1M" # Check every minute
        self.set_market("NYSE")
        
        # Risk Parameters
        self.stop_loss_pct = 0.01
        self.take_profit_pct = 0.02
        self.rsi_period = 14
        
    def on_trading_iteration(self):
        # Fetch historical data (e.g. last 2 days to ensure enough data for indicators)
        bars = self.get_historical_prices(self.symbol, 2, "day") 
        # Note: Lumibot usually returns pandas DataFrame with columns: open, high, low, close, volume
        # But we need granular data for intraday. 
        # Let's request minute bars.
        
        # Actually proper way in lumibot for intraday is:
        data = self.get_historical_prices(self.symbol, 200, "minute")
        
        if data is None:
            return

        df = data.df
        if df is None or df.empty:
            return
        
        # Calculate Indicators
        # VWAP
        vwap = VolumeWeightedAveragePrice(
            high=df['high'], 
            low=df['low'], 
            close=df['close'], 
            volume=df['volume']
        )
        df['vwap'] = vwap.volume_weighted_average_price()
        
        # RSI
        rsi = RSIIndicator(close=df['close'], window=self.rsi_period)
        df['rsi'] = rsi.rsi()
        
        # Get latest values
        last_close = df.iloc[-1]['close']
        last_vwap = df.iloc[-1]['vwap']
        last_rsi = df.iloc[-1]['rsi']
        
        self.log_message(f"Price: {last_close}, VWAP: {last_vwap}, RSI: {last_rsi}")
        
        # Trading Logic
        position = self.get_position(self.symbol)
        
        # Entry Conditions
        if position is None:
            # Long Entry: Price > VWAP and RSI > 50 (bullish momentum)
            if last_close > last_vwap and last_rsi > 50 and last_rsi < 70:
                quantity = self.cash // last_close
                if quantity > 0:
                    order = self.create_order(
                        self.symbol, 
                        quantity, 
                        "buy", 
                        take_profit_price=last_close * (1 + self.take_profit_pct),
                        stop_loss_price=last_close * (1 - self.stop_loss_pct)
                    )
                    self.submit_order(order)
                    self.log_message(f"BUY Order Submitted at {last_close}")
            
            # Short Entry: Price < VWAP and RSI < 50 (bearish momentum)
            elif last_close < last_vwap and last_rsi < 50 and last_rsi > 30:
                # Assuming margin account capability
                quantity = self.cash // last_close # Simplified sizing
                if quantity > 0:
                    order = self.create_order(
                        self.symbol, 
                        quantity, 
                        "sell", 
                        take_profit_price=last_close * (1 - self.take_profit_pct),
                        stop_loss_price=last_close * (1 + self.stop_loss_pct)
                    )
                    self.submit_order(order)
                    self.log_message(f"SELL Order Submitted at {last_close}")

    def on_abrupt_closing(self):
        self.sell_all()
