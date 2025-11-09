"""
Hibernation Awakening Strategy

Core Concept:
Detects low-volatility accumulation phases ("hibernation") and enters when
volume breaks out, signaling the awakening.

Entry Conditions:
1. Low ATR (bottom 30th percentile) - "hibernation"
2. Low price efficiency (sideways movement)
3. Volume contraction (volume variance < 25% of historical)
4. Price below VWAP (accumulation zone)
5. Volume spike (2x average) triggers entry

Exit Conditions:
- ATR-based trailing stop (2.5x ATR below peak)
- Time expiry (10 days max)
- RSI divergence exit

Risk Management:
- Dynamic position sizing: (Equity × Risk%) / ATR
- Maximum 0.5-1.5% risk per trade
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class Trade:
    """Represents a single trade"""
    entry_time: int
    entry_price: float
    exit_time: Optional[int] = None
    exit_price: Optional[float] = None
    position_size: float = 0.0
    stop_loss: float = 0.0
    exit_reason: Optional[str] = None

    def is_open(self) -> bool:
        return self.exit_time is None

    def pnl(self) -> float:
        if not self.exit_price:
            return 0.0
        return (self.exit_price - self.entry_price) * self.position_size

    def pnl_pct(self) -> float:
        if not self.exit_price:
            return 0.0
        return (self.exit_price - self.entry_price) / self.entry_price


class HibernationAwakeningStrategy:
    """
    Hibernation Awakening trading strategy
    """

    def __init__(self, params: Optional[Dict] = None):
        """
        Initialize strategy with parameters

        Args:
            params: Strategy parameters (uses defaults if None)
        """
        # Default parameters
        default_params = {
            'atr_period': 14,
            'atr_percentile_low': 30,  # Bottom 30% for hibernation
            'vol_lookback': 20,
            'vol_variance_limit': 0.25,  # Volume variance < 25%
            'vol_spike_threshold': 2.0,  # 2x average volume
            'vwap_period': 20,
            'rsi_period': 14,
            'rsi_exit_threshold': 70,  # Exit on overbought
            'atr_stop_mult': 2.5,  # Trailing stop distance
            'risk_per_trade': 0.01,  # 1% risk per trade
            'time_expiry_days': 10,  # Max trade duration
        }

        self.params = {**default_params, **(params or {})}
        self.trades: List[Trade] = []
        self.current_trade: Optional[Trade] = None

    def calculate_atr(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Average True Range"""
        high = df['high']
        low = df['low']
        close = df['close']

        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())

        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()

        return atr

    def calculate_vwap(self, df: pd.DataFrame, period: int = 20) -> pd.Series:
        """Calculate Volume Weighted Average Price"""
        typical_price = (df['high'] + df['low'] + df['close']) / 3
        vwap = (typical_price * df['volume']).rolling(period).sum() / \
               df['volume'].rolling(period).sum()
        return vwap

    def calculate_rsi(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def is_hibernation_phase(
        self,
        df: pd.DataFrame,
        idx: int,
        atr: pd.Series
    ) -> bool:
        """
        Check if market is in hibernation phase (low volatility accumulation)

        Args:
            df: Price data
            idx: Current index
            atr: ATR series

        Returns:
            True if in hibernation phase
        """
        # Need enough history
        lookback = max(self.params['atr_period'], self.params['vol_lookback'])
        if idx < lookback:
            return False

        # Condition 1: Low ATR (bottom percentile)
        atr_lookback = atr.iloc[max(0, idx-100):idx]
        atr_current = atr.iloc[idx]
        atr_percentile_threshold = np.percentile(atr_lookback, self.params['atr_percentile_low'])

        if atr_current > atr_percentile_threshold:
            return False

        # Condition 2: Low price efficiency (sideways)
        close_window = df['close'].iloc[idx-self.params['vol_lookback']:idx]
        price_range = close_window.max() - close_window.min()
        price_efficiency = price_range / close_window.mean() if close_window.mean() > 0 else 1

        if price_efficiency > 0.15:  # More than 15% range = not sideways
            return False

        # Condition 3: Volume contraction
        volume_window = df['volume'].iloc[idx-self.params['vol_lookback']:idx]
        volume_variance = volume_window.std() / volume_window.mean() if volume_window.mean() > 0 else 1

        if volume_variance > self.params['vol_variance_limit']:
            return False

        return True

    def check_entry_signal(
        self,
        df: pd.DataFrame,
        idx: int,
        atr: pd.Series,
        vwap: pd.Series
    ) -> bool:
        """
        Check if entry conditions are met

        Args:
            df: Price data
            idx: Current index
            atr: ATR series
            vwap: VWAP series

        Returns:
            True if should enter trade
        """
        # Don't enter if already in trade
        if self.current_trade and self.current_trade.is_open():
            return False

        # Must be in hibernation phase first
        if not self.is_hibernation_phase(df, idx, atr):
            return False

        # Condition 4: Price below VWAP (accumulation)
        if df['close'].iloc[idx] > vwap.iloc[idx]:
            return False

        # Condition 5: Volume spike (awakening)
        volume_avg = df['volume'].iloc[idx-self.params['vol_lookback']:idx].mean()
        volume_current = df['volume'].iloc[idx]

        if volume_current < volume_avg * self.params['vol_spike_threshold']:
            return False

        return True

    def check_exit_signal(
        self,
        df: pd.DataFrame,
        idx: int,
        trade: Trade,
        atr: pd.Series,
        rsi: pd.Series
    ) -> Tuple[bool, str]:
        """
        Check if exit conditions are met

        Args:
            df: Price data
            idx: Current index
            trade: Current open trade
            atr: ATR series
            rsi: RSI series

        Returns:
            Tuple of (should_exit, exit_reason)
        """
        current_price = df['close'].iloc[idx]
        current_time = df.index[idx] if hasattr(df.index[idx], 'timestamp') else idx

        # Exit 1: Trailing stop
        if current_price < trade.stop_loss:
            return True, "TRAILING_STOP"

        # Exit 2: Time expiry
        if hasattr(df.index, 'to_pydatetime'):
            # Time-based index
            time_diff = (current_time - trade.entry_time).days
            if time_diff > self.params['time_expiry_days']:
                return True, "TIME_EXPIRY"
        else:
            # Index-based (count candles)
            if idx - trade.entry_time > self.params['time_expiry_days']:
                return True, "TIME_EXPIRY"

        # Exit 3: RSI overbought
        if rsi.iloc[idx] > self.params['rsi_exit_threshold']:
            return True, "RSI_OVERBOUGHT"

        # Update trailing stop (move up as price increases)
        atr_current = atr.iloc[idx]
        new_stop = current_price - (atr_current * self.params['atr_stop_mult'])
        if new_stop > trade.stop_loss:
            trade.stop_loss = new_stop

        return False, ""

    def calculate_position_size(
        self,
        equity: float,
        entry_price: float,
        atr: float
    ) -> float:
        """
        Calculate position size based on risk and volatility

        Args:
            equity: Current account equity
            entry_price: Entry price
            atr: Current ATR

        Returns:
            Position size (number of units)
        """
        risk_amount = equity * self.params['risk_per_trade']

        # Position size = Risk Amount / (ATR * stop_mult)
        # This ensures we risk exactly risk_per_trade % if stopped out
        stop_distance = atr * self.params['atr_stop_mult']

        if stop_distance > 0:
            position_size = risk_amount / stop_distance
        else:
            position_size = 0

        return position_size

    def run(self, df: pd.DataFrame, initial_equity: float = 10000) -> Dict:
        """
        Run strategy on historical data

        Args:
            df: DataFrame with OHLCV data (must have: open, high, low, close, volume)
            initial_equity: Starting equity (default: $10,000)

        Returns:
            Dictionary with backtest results
        """
        # Reset state
        self.trades = []
        self.current_trade = None

        # Calculate indicators
        atr = self.calculate_atr(df, self.params['atr_period'])
        vwap = self.calculate_vwap(df, self.params['vwap_period'])
        rsi = self.calculate_rsi(df, self.params['rsi_period'])

        # Run through each candle
        equity = initial_equity

        for idx in range(len(df)):
            timestamp = df.index[idx] if hasattr(df.index[idx], 'timestamp') else idx

            # Check for exit if in trade
            if self.current_trade and self.current_trade.is_open():
                should_exit, exit_reason = self.check_exit_signal(
                    df, idx, self.current_trade, atr, rsi
                )

                if should_exit:
                    # Close trade
                    self.current_trade.exit_time = timestamp
                    self.current_trade.exit_price = df['close'].iloc[idx]
                    self.current_trade.exit_reason = exit_reason

                    # Update equity
                    pnl = self.current_trade.pnl()
                    equity += pnl

                    # Store completed trade
                    self.trades.append(self.current_trade)
                    self.current_trade = None

            # Check for entry if not in trade
            elif self.check_entry_signal(df, idx, atr, vwap):
                entry_price = df['close'].iloc[idx]
                atr_current = atr.iloc[idx]

                # Calculate position size
                position_size = self.calculate_position_size(equity, entry_price, atr_current)

                # Calculate initial stop loss
                stop_loss = entry_price - (atr_current * self.params['atr_stop_mult'])

                # Open new trade
                self.current_trade = Trade(
                    entry_time=timestamp,
                    entry_price=entry_price,
                    position_size=position_size,
                    stop_loss=stop_loss
                )

        # Close any open trade at end
        if self.current_trade and self.current_trade.is_open():
            self.current_trade.exit_time = df.index[-1] if hasattr(df.index[-1], 'timestamp') else len(df)-1
            self.current_trade.exit_price = df['close'].iloc[-1]
            self.current_trade.exit_reason = "END_OF_DATA"
            equity += self.current_trade.pnl()
            self.trades.append(self.current_trade)
            self.current_trade = None

        # Calculate results
        return self._calculate_results(initial_equity, equity)

    def _calculate_results(self, initial_equity: float, final_equity: float) -> Dict:
        """Calculate performance metrics"""

        if not self.trades:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'total_return': 0.0,
                'profit_factor': 0.0,
                'sharpe_ratio': 0.0,
                'sortino_ratio': 0.0,
                'max_drawdown': 0.0,
                'trades': []
            }

        winning_trades = [t for t in self.trades if t.pnl() > 0]
        losing_trades = [t for t in self.trades if t.pnl() <= 0]

        total_profit = sum(t.pnl() for t in winning_trades)
        total_loss = abs(sum(t.pnl() for t in losing_trades))

        profit_factor = total_profit / total_loss if total_loss > 0 else 0

        # Simple Sharpe/Sortino (would need returns series for proper calculation)
        returns = [t.pnl_pct() for t in self.trades]
        mean_return = np.mean(returns) if returns else 0
        std_return = np.std(returns) if returns else 1
        downside_std = np.std([r for r in returns if r < 0]) if returns else 1

        sharpe_ratio = (mean_return / std_return) * np.sqrt(252) if std_return > 0 else 0
        sortino_ratio = (mean_return / downside_std) * np.sqrt(252) if downside_std > 0 else 0

        return {
            'total_trades': len(self.trades),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'total_return': (final_equity - initial_equity) / initial_equity,
            'profit_factor': profit_factor,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'max_drawdown': 0.0,  # TODO: Calculate from equity curve
            'trades': [
                {
                    'entry_time': t.entry_time,
                    'entry_price': t.entry_price,
                    'exit_time': t.exit_time,
                    'exit_price': t.exit_price,
                    'pnl': t.pnl(),
                    'pnl_pct': t.pnl_pct(),
                    'exit_reason': t.exit_reason
                }
                for t in self.trades
            ]
        }
