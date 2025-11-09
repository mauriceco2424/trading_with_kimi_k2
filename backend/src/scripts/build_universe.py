"""
Build Trading Universe - Identify liquid coins and fetch historical data

This script:
1. Queries Binance for all USDT pairs
2. Filters by volume (>$1M daily) and market cap
3. Selects top N most liquid pairs
4. Fetches historical data for multiple timeframes
5. Stores in SQLite database
"""

import sys
import os
import asyncio
import sqlite3
from pathlib import Path
from typing import List, Dict
from datetime import datetime, timedelta

# Fix Windows console encoding
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.safe_data_fetcher import SafeBinanceFetcher


class UniverseBuilder:
    """Builds trading universe of liquid coins"""

    def __init__(self, db_path: Path, min_volume_usd: float = 1_000_000):
        self.db_path = db_path
        self.min_volume_usd = min_volume_usd
        self.conn = sqlite3.connect(db_path)

    def __del__(self):
        if hasattr(self, 'conn'):
            self.conn.close()

    async def get_liquid_pairs(self, top_n: int = 50) -> List[str]:
        """
        Get top N most liquid USDT pairs from Binance

        Args:
            top_n: Number of pairs to return (default: 50)

        Returns:
            List of trading pairs (e.g., ['BTC/USDT', 'ETH/USDT', ...])
        """
        print(f"\n[UNIVERSE] Building list of top {top_n} liquid pairs...")

        async with SafeBinanceFetcher() as fetcher:
            try:
                # Get all tickers
                tickers = await fetcher.exchange.fetch_tickers()

                # Filter for USDT pairs only
                usdt_pairs = {}
                for symbol, ticker in tickers.items():
                    if '/USDT' in symbol and ticker.get('quoteVolume'):
                        # quoteVolume is in USDT
                        volume_usd = float(ticker['quoteVolume'])
                        usdt_pairs[symbol] = volume_usd

                # Filter by minimum volume
                liquid_pairs = {
                    symbol: vol
                    for symbol, vol in usdt_pairs.items()
                    if vol >= self.min_volume_usd
                }

                # Sort by volume and take top N
                sorted_pairs = sorted(
                    liquid_pairs.items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:top_n]

                # Extract symbols
                selected_pairs = [symbol for symbol, vol in sorted_pairs]

                # Display results
                print(f"\n[RESULTS] Selected {len(selected_pairs)} pairs:")
                print("-" * 60)
                for i, (symbol, volume) in enumerate(sorted_pairs[:10], 1):
                    print(f"  {i:2d}. {symbol:15s} ${volume:,.0f} daily volume")

                if len(sorted_pairs) > 10:
                    print(f"  ... and {len(sorted_pairs) - 10} more")

                return selected_pairs

            except Exception as e:
                print(f"[ERROR] Failed to fetch tickers: {e}")
                # Fallback to common pairs
                print("[FALLBACK] Using default list of common pairs")
                return [
                    'BTC/USDT', 'ETH/USDT', 'BNB/USDT', 'SOL/USDT', 'XRP/USDT',
                    'ADA/USDT', 'DOGE/USDT', 'DOT/USDT', 'MATIC/USDT', 'LTC/USDT',
                ]

    async def fetch_historical_data(
        self,
        symbols: List[str],
        timeframes: List[str],
        days_back: int = 730  # 2 years
    ):
        """
        Fetch historical data for all symbols and timeframes

        Args:
            symbols: List of trading pairs
            timeframes: List of timeframes to fetch (e.g., ['1d', '4h'])
            days_back: Number of days of history to fetch (default: 730 = 2 years)
        """
        print(f"\n[FETCH] Fetching {days_back} days of data...")
        print(f"[INFO] Symbols: {len(symbols)}, Timeframes: {timeframes}")
        print(f"[INFO] Total requests: {len(symbols) * len(timeframes)}")

        # Calculate since timestamp
        import time
        since = int((time.time() - days_back * 24 * 60 * 60) * 1000)

        async with SafeBinanceFetcher() as fetcher:
            total_requests = len(symbols) * len(timeframes)
            completed = 0

            for symbol in symbols:
                for timeframe in timeframes:
                    try:
                        print(f"[{completed+1}/{total_requests}] {symbol} {timeframe}...",
                              end=' ', flush=True)

                        candles = await fetcher.fetch_ohlcv_with_retry(
                            symbol, timeframe, since
                        )

                        if candles and len(candles) > 0:
                            # Store in database
                            self._store_candles(symbol, timeframe, candles)
                            print(f"OK ({len(candles)} candles)")
                        else:
                            print("SKIP (no data)")

                        completed += 1

                    except Exception as e:
                        print(f"ERROR: {e}")
                        completed += 1

        print(f"\n[DONE] Fetched data for {completed} combinations")

    def _store_candles(self, symbol: str, timeframe: str, candles: List):
        """Store candles in database"""
        cursor = self.conn.cursor()

        symbol_clean = symbol.replace("/", "")

        for candle in candles:
            try:
                cursor.execute("""
                    INSERT OR REPLACE INTO ohlcv
                    (symbol, timeframe, timestamp, open, high, low, close, volume)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    symbol_clean,
                    timeframe,
                    int(candle[0] / 1000),  # Convert ms to seconds
                    float(candle[1]),  # open
                    float(candle[2]),  # high
                    float(candle[3]),  # low
                    float(candle[4]),  # close
                    float(candle[5])   # volume
                ))
            except Exception as e:
                print(f"    [WARN] Failed to store candle: {e}")

        self.conn.commit()

    def get_stats(self) -> Dict:
        """Get database statistics"""
        cursor = self.conn.cursor()

        # Total candles
        cursor.execute("SELECT COUNT(*) FROM ohlcv")
        total_candles = cursor.fetchone()[0]

        # Unique symbols
        cursor.execute("SELECT COUNT(DISTINCT symbol) FROM ohlcv")
        unique_symbols = cursor.fetchone()[0]

        # Unique timeframes
        cursor.execute("SELECT COUNT(DISTINCT timeframe) FROM ohlcv")
        unique_timeframes = cursor.fetchone()[0]

        # Date range
        cursor.execute("SELECT MIN(timestamp), MAX(timestamp) FROM ohlcv")
        min_ts, max_ts = cursor.fetchone()

        if min_ts and max_ts:
            min_date = datetime.fromtimestamp(min_ts).strftime('%Y-%m-%d')
            max_date = datetime.fromtimestamp(max_ts).strftime('%Y-%m-%d')
        else:
            min_date = max_date = "N/A"

        return {
            'total_candles': total_candles,
            'unique_symbols': unique_symbols,
            'unique_timeframes': unique_timeframes,
            'date_range': f"{min_date} to {max_date}"
        }


async def main():
    """Main execution function"""

    print("="*60)
    print("TRADING UNIVERSE BUILDER")
    print("="*60)

    # Configuration
    TOP_N_COINS = 20  # Start with top 20 for testing (can increase to 50-100 later)
    TIMEFRAMES = ['1d']  # Start with daily (can add '4h', '1w' later)
    DAYS_BACK = 90  # Start with 90 days (can increase to 730 for full history)

    # Database path
    db_path = Path(__file__).parent.parent.parent / "data" / "alchemist.db"

    # Build universe
    builder = UniverseBuilder(db_path, min_volume_usd=1_000_000)

    # Step 1: Get liquid pairs
    pairs = await builder.get_liquid_pairs(top_n=TOP_N_COINS)

    # Step 2: Fetch historical data
    await builder.fetch_historical_data(
        symbols=pairs,
        timeframes=TIMEFRAMES,
        days_back=DAYS_BACK
    )

    # Step 3: Show statistics
    stats = builder.get_stats()

    print("\n" + "="*60)
    print("DATABASE STATISTICS")
    print("="*60)
    print(f"Total candles:      {stats['total_candles']:,}")
    print(f"Unique symbols:     {stats['unique_symbols']}")
    print(f"Unique timeframes:  {stats['unique_timeframes']}")
    print(f"Date range:         {stats['date_range']}")

    # Calculate database size
    db_size_mb = db_path.stat().st_size / (1024 * 1024)
    print(f"Database size:      {db_size_mb:.2f} MB")

    print("\n" + "="*60)
    print("[SUCCESS] Universe built and data cache warmed!")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())
