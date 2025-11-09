"""
Test the safe_data_fetcher with a small dataset
"""
import sys
import os
import asyncio
from pathlib import Path

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')

# Add utils to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.safe_data_fetcher import SafeBinanceFetcher
import sqlite3

async def test_fetcher():
    """Test fetching data for a few symbols"""

    print("[INFO] Testing Safe Binance Data Fetcher")
    print("-" * 50)

    # Test with just 3 symbols to keep it quick
    test_symbols = ["BTC/USDT", "ETH/USDT", "BNB/USDT"]
    timeframe = "1d"

    print(f"[TEST] Fetching {len(test_symbols)} symbols: {test_symbols}")
    print(f"[TEST] Timeframe: {timeframe}")
    print(f"[TEST] Rate limit: 8 req/sec (safe mode)")
    print()

    # Fetch data using async context manager
    try:
        async with SafeBinanceFetcher(rate_limit_ms=125) as fetcher:
            # Since timestamp (30 days ago for testing)
            import time as time_module
            since = int((time_module.time() - 30 * 24 * 60 * 60) * 1000)

            # Fetch each symbol
            results = {}
            for symbol in test_symbols:
                print(f"[FETCH] {symbol}...")
                df = await fetcher.fetch_ohlcv_with_retry(symbol, timeframe, since)
                results[symbol] = df

        print("\n[SUCCESS] Data fetched successfully!")
        print("-" * 50)

        # Display results
        for symbol, candles in results.items():
            if candles is not None and len(candles) > 0:
                print(f"\n{symbol}:")
                print(f"  Rows: {len(candles)}")
                print(f"  Columns: [timestamp, open, high, low, close, volume]")
                print(f"  Latest close: ${candles[-1][4]:.2f}")  # close is index 4
            else:
                print(f"\n{symbol}: No data received")

        # Test database storage
        print("\n[INFO] Testing database storage...")
        db_path = Path(__file__).parent.parent.parent / "data" / "alchemist.db"
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Store first symbol's data
        symbol = test_symbols[0].replace("/", "")
        candles = results[test_symbols[0]]

        if candles is not None and len(candles) > 0:
            for candle in candles:
                # candle format: [timestamp, open, high, low, close, volume]
                cursor.execute("""
                    INSERT OR REPLACE INTO ohlcv
                    (symbol, timeframe, timestamp, open, high, low, close, volume)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    symbol,
                    timeframe,
                    int(candle[0] / 1000),  # Convert ms to seconds
                    float(candle[1]),  # open
                    float(candle[2]),  # high
                    float(candle[3]),  # low
                    float(candle[4]),  # close
                    float(candle[5])   # volume
                ))

            conn.commit()

            # Verify storage
            cursor.execute("""
                SELECT COUNT(*) FROM ohlcv
                WHERE symbol = ? AND timeframe = ?
            """, (symbol, timeframe))

            count = cursor.fetchone()[0]
            print(f"[OK] Stored {count} candles for {test_symbols[0]} in database")

        conn.close()

        print("\n" + "=" * 50)
        print("[DONE] All tests passed!")
        print("=" * 50)

    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True

if __name__ == "__main__":
    # Run the async test
    success = asyncio.run(test_fetcher())
    sys.exit(0 if success else 1)
