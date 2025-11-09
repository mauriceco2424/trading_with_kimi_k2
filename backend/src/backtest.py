"""
Backtesting Framework

Loads data from SQLite cache and runs strategies on historical data.
Calculates comprehensive performance metrics.
"""

import sys
import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

# Add to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from strategies.hibernation_awakening import HibernationAwakeningStrategy


class Backtester:
    """Main backtesting engine"""

    def __init__(self, db_path: Path):
        """
        Initialize backtester

        Args:
            db_path: Path to SQLite database with OHLCV data
        """
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)

    def __del__(self):
        if hasattr(self, 'conn'):
            self.conn.close()

    def load_data(
        self,
        symbol: str,
        timeframe: str = '1d',
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Load OHLCV data from database

        Args:
            symbol: Trading pair (e.g., 'BTCUSDT')
            timeframe: Timeframe (e.g., '1d', '4h')
            start_date: Start date (YYYY-MM-DD) or None for all
            end_date: End date (YYYY-MM-DD) or None for all

        Returns:
            DataFrame with OHLCV data indexed by timestamp
        """
        query = """
            SELECT timestamp, open, high, low, close, volume
            FROM ohlcv
            WHERE symbol = ? AND timeframe = ?
        """
        params = [symbol, timeframe]

        if start_date:
            query += " AND timestamp >= ?"
            params.append(int(pd.Timestamp(start_date).timestamp()))

        if end_date:
            query += " AND timestamp <= ?"
            params.append(int(pd.Timestamp(end_date).timestamp()))

        query += " ORDER BY timestamp"

        df = pd.read_sql_query(query, self.conn, params=params)

        if df.empty:
            raise ValueError(f"No data found for {symbol} {timeframe}")

        # Convert timestamp to datetime index
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
        df.set_index('timestamp', inplace=True)

        return df

    def run_backtest(
        self,
        strategy,
        symbol: str,
        timeframe: str = '1d',
        initial_equity: float = 10000,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict:
        """
        Run backtest for a strategy

        Args:
            strategy: Strategy instance (must have .run() method)
            symbol: Trading pair
            timeframe: Timeframe
            initial_equity: Starting capital
            start_date: Start date or None
            end_date: End date or None

        Returns:
            Dictionary with backtest results
        """
        # Load data
        df = self.load_data(symbol, timeframe, start_date, end_date)

        print(f"\n[BACKTEST] {symbol} {timeframe}")
        print(f"  Period: {df.index[0].strftime('%Y-%m-%d')} to {df.index[-1].strftime('%Y-%m-%d')}")
        print(f"  Candles: {len(df)}")
        print(f"  Initial Equity: ${initial_equity:,.2f}")

        # Run strategy
        results = strategy.run(df, initial_equity)

        # Add metadata
        results['symbol'] = symbol
        results['timeframe'] = timeframe
        results['start_date'] = df.index[0].strftime('%Y-%m-%d')
        results['end_date'] = df.index[-1].strftime('%Y-%m-%d')
        results['candles'] = len(df)
        results['initial_equity'] = initial_equity
        results['final_equity'] = initial_equity * (1 + results['total_return'])

        return results

    def print_results(self, results: Dict):
        """
        Print backtest results in a readable format

        Args:
            results: Results dictionary from run_backtest
        """
        print("\n" + "="*60)
        print("BACKTEST RESULTS")
        print("="*60)
        print(f"Symbol:           {results['symbol']}")
        print(f"Timeframe:        {results['timeframe']}")
        print(f"Period:           {results['start_date']} to {results['end_date']}")
        print(f"Candles:          {results['candles']}")
        print()
        print(f"Initial Equity:   ${results['initial_equity']:,.2f}")
        print(f"Final Equity:     ${results['final_equity']:,.2f}")
        print(f"Total Return:     {results['total_return']*100:+.2f}%")
        print()
        print(f"Total Trades:     {results['total_trades']}")
        print(f"Winning Trades:   {results['winning_trades']}")
        print(f"Losing Trades:    {results['losing_trades']}")

        if results['total_trades'] > 0:
            win_rate = results['winning_trades'] / results['total_trades'] * 100
            print(f"Win Rate:         {win_rate:.1f}%")

        print()
        print(f"Profit Factor:    {results['profit_factor']:.2f}")
        print(f"Sharpe Ratio:     {results['sharpe_ratio']:.2f}")
        print(f"Sortino Ratio:    {results['sortino_ratio']:.2f}")
        print(f"Max Drawdown:     {results['max_drawdown']*100:.2f}%")

        # Show sample trades
        if results['trades']:
            print("\n" + "-"*60)
            print("SAMPLE TRADES (first 5)")
            print("-"*60)
            print(f"{'Entry':<12} {'Exit':<12} {'Entry $':<10} {'Exit $':<10} {'P&L %':<8} {'Reason':<15}")
            print("-"*60)

            for trade in results['trades'][:5]:
                entry_time = pd.Timestamp(trade['entry_time']) if isinstance(trade['entry_time'], (int, float)) else trade['entry_time']
                exit_time = pd.Timestamp(trade['exit_time']) if isinstance(trade['exit_time'], (int, float)) else trade['exit_time']

                print(f"{str(entry_time)[:10]:<12} "
                      f"{str(exit_time)[:10]:<12} "
                      f"${trade['entry_price']:<9.2f} "
                      f"${trade['exit_price']:<9.2f} "
                      f"{trade['pnl_pct']*100:+7.2f}% "
                      f"{trade['exit_reason']:<15}")

            if len(results['trades']) > 5:
                print(f"... and {len(results['trades']) - 5} more trades")

        print("="*60)


def run_simple_backtest():
    """Run a simple backtest example"""

    # Paths
    db_path = Path(__file__).parent.parent / "data" / "alchemist.db"

    if not db_path.exists():
        print(f"[ERROR] Database not found: {db_path}")
        print("[ACTION] Run build_universe.py first to populate data")
        return False

    # Initialize backtester
    backtester = Backtester(db_path)

    # Initialize strategy with default parameters
    strategy = HibernationAwakeningStrategy()

    # Run backtest on BTC
    try:
        results = backtester.run_backtest(
            strategy=strategy,
            symbol='BTCUSDT',
            timeframe='1d',
            initial_equity=10000
        )

        # Print results
        backtester.print_results(results)

        return True

    except Exception as e:
        print(f"\n[ERROR] Backtest failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_simple_backtest()
    sys.exit(0 if success else 1)
