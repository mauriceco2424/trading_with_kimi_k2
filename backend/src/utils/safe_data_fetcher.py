# ══════════════════════════════════════════════════════════════════════════════
# SAFE BINANCE DATA FETCHER v3.0.1
# Async parallel fetching with conservative rate limiting (8 req/sec)
# ══════════════════════════════════════════════════════════════════════════════
#
# BINANCE API LIMITS (Official 2025):
# - Klines endpoint weight: 2 per request
# - Total weight limit: 1200 per minute
# - Theoretical max: 600 req/min = 10 req/sec
# - Safe rate with buffer: 8 req/sec (480 req/min, 20% safety margin)
#
# BAN SYSTEM:
# - HTTP 429: Rate limit warning
# - HTTP 418: IP BAN (2 minutes to 3 days escalating)
# - Response headers show X-MBX-USED-WEIGHT for monitoring
#
# PERFORMANCE:
# - 100 coins × 3 timeframes = 300 requests
# - At 8 req/sec: 37.5 seconds
# - At 2 req/sec (default): 150 seconds
# - Speed improvement: 4x faster, zero ban risk
#
# ══════════════════════════════════════════════════════════════════════════════

import asyncio
import time
import sqlite3
import pandas as pd
from datetime import datetime
from typing import List, Tuple, Optional
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.console import Console

try:
    import ccxt.async_support as ccxt
except ImportError:
    print("❌ ccxt not installed. Run: pip install ccxt")
    raise

console = Console()


class SafeBinanceFetcher:
    """
    Safe async Binance data fetcher with exponential backoff and rate limit monitoring.

    Rate limiting strategy:
    - Base rate: 8 requests/second (125ms between requests)
    - Safety margin: 20% below Binance limits
    - Concurrency limit: 8 simultaneous requests
    - Auto-throttles on 429 errors
    - Emergency stop on 418 (IP ban)
    """

    # Official Binance limits
    WEIGHT_LIMIT_PER_MINUTE = 1200
    KLINES_WEIGHT = 2
    MAX_THEORETICAL_RATE = WEIGHT_LIMIT_PER_MINUTE / KLINES_WEIGHT / 60  # 10 req/sec

    # Safe rate with 20% buffer
    SAFE_RATE_PER_SECOND = int(MAX_THEORETICAL_RATE * 0.8)  # 8 req/sec
    RATE_LIMIT_MS = int(1000 / SAFE_RATE_PER_SECOND)  # 125ms between requests

    def __init__(self, rate_limit_ms: Optional[int] = None):
        """
        Initialize fetcher with custom rate limit.

        Args:
            rate_limit_ms: Milliseconds between requests (default: 125ms = 8 req/sec)
        """
        self.rate_limit_ms = rate_limit_ms or self.RATE_LIMIT_MS
        self.requests_this_minute = []
        self.total_requests = 0
        self.total_errors = 0
        self.ban_count = 0

        console.print(f"[cyan]🚀 Initializing safe Binance fetcher[/cyan]")
        console.print(f"   Rate limit: {self.rate_limit_ms}ms between requests ({1000/self.rate_limit_ms:.1f} req/sec)")
        console.print(f"   Max concurrent: {self.SAFE_RATE_PER_SECOND}")
        console.print(f"   Safety margin: 20% below Binance limits")

    async def __aenter__(self):
        """Async context manager entry."""
        self.exchange = ccxt.binance({
            'enableRateLimit': True,
            'rateLimit': self.rate_limit_ms,
            'options': {
                'defaultType': 'spot',
                'adjustForTimeDifference': True
            }
        })
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.exchange.close()

    def _log_request(self):
        """Track request rate for monitoring."""
        now = time.time()
        self.requests_this_minute = [t for t in self.requests_this_minute if now - t < 60]
        self.requests_this_minute.append(now)
        self.total_requests += 1

        # Emergency circuit breaker
        if len(self.requests_this_minute) > 500:  # 83% of limit
            raise Exception(f"🚨 EMERGENCY STOP: {len(self.requests_this_minute)} requests in last minute (limit: 600)")

    async def fetch_ohlcv_with_retry(self, symbol: str, timeframe: str,
                                    since: int, max_retries: int = 5) -> Optional[List]:
        """
        Fetch OHLCV data with exponential backoff retry logic.

        Args:
            symbol: Trading pair (e.g., 'BTC/USDT')
            timeframe: Candle timeframe (e.g., '1d', '4h', '1w')
            since: Start timestamp in milliseconds
            max_retries: Maximum retry attempts

        Returns:
            List of OHLCV candles or None if failed
        """
        for attempt in range(max_retries):
            try:
                self._log_request()

                # Fetch with max 1000 candles per request
                ohlcv = await self.exchange.fetch_ohlcv(
                    symbol=symbol,
                    timeframe=timeframe,
                    since=since,
                    limit=1000
                )

                # Check response headers for weight usage
                if hasattr(self.exchange, 'last_response_headers'):
                    used_weight = self.exchange.last_response_headers.get('x-mbx-used-weight-1m', 'N/A')
                    if used_weight != 'N/A' and int(used_weight) > 900:
                        console.print(f"[yellow]⚠️  High weight usage: {used_weight}/1200, slowing down[/yellow]")
                        await asyncio.sleep(5)  # Emergency brake

                return ohlcv

            except ccxt.RateLimitExceeded as e:
                # Got HTTP 429 - back off exponentially
                wait_time = 2 ** attempt  # 1s, 2s, 4s, 8s, 16s
                console.print(f"[yellow]⚠️  Rate limit (429) for {symbol} {timeframe}, "
                            f"waiting {wait_time}s (attempt {attempt+1}/{max_retries})[/yellow]")
                await asyncio.sleep(wait_time)

            except ccxt.DDoSProtection as e:
                # Got HTTP 418 - IP BAN!
                self.ban_count += 1
                console.print(f"[bold red]🚨 IP BANNED (418)! Stopping all requests.[/bold red]")
                console.print(f"   Error: {str(e)}")
                console.print(f"   Check Retry-After header for ban duration")
                raise Exception("IP_BANNED") from e

            except ccxt.NetworkError as e:
                # Network issue - short retry
                console.print(f"[yellow]⚠️  Network error for {symbol} {timeframe}: {e}[/yellow]")
                await asyncio.sleep(1)

            except Exception as e:
                # Other error - log and skip
                self.total_errors += 1
                console.print(f"[red]❌ Error fetching {symbol} {timeframe}: {e}[/red]")
                return None

        # Failed after all retries
        console.print(f"[red]❌ Failed {symbol} {timeframe} after {max_retries} attempts[/red]")
        return None

    async def fetch_all_timeframes(self, coins: List[str], timeframes: List[str],
                                  since: int, db_conn: sqlite3.Connection) -> dict:
        """
        Fetch OHLCV data for all coins and timeframes with controlled concurrency.

        Args:
            coins: List of trading pairs
            timeframes: List of timeframes to fetch
            since: Start timestamp in milliseconds
            db_conn: SQLite database connection for storage

        Returns:
            Dictionary with fetch statistics
        """
        # Create task list
        tasks = [
            (coin, tf, since)
            for coin in coins
            for tf in timeframes
        ]

        console.print(f"\n[cyan]📊 Fetching {len(tasks)} datasets ({len(coins)} coins × {len(timeframes)} timeframes)[/cyan]")
        console.print(f"   Estimated time: {len(tasks) / self.SAFE_RATE_PER_SECOND:.1f} seconds at {self.SAFE_RATE_PER_SECOND} req/sec\n")

        # Execute with controlled concurrency
        semaphore = asyncio.Semaphore(self.SAFE_RATE_PER_SECOND)
        results = []
        failed = []

        async def throttled_fetch(coin, timeframe, since):
            async with semaphore:
                result = await self.fetch_ohlcv_with_retry(coin, timeframe, since)
                return (coin, timeframe, result)

        # Progress bar
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            console=console
        ) as progress:
            task = progress.add_task("Fetching candles...", total=len(tasks))

            for coro in asyncio.as_completed([throttled_fetch(c, tf, s) for c, tf, s in tasks]):
                coin, timeframe, data = await coro
                progress.advance(task)

                if data:
                    results.append((coin, timeframe, data))
                    # Store in database
                    await self._store_ohlcv(db_conn, coin, timeframe, data)
                else:
                    failed.append((coin, timeframe))

        # Summary statistics
        stats = {
            "total_requested": len(tasks),
            "successful": len(results),
            "failed": len(failed),
            "total_candles": sum(len(data) for _, _, data in results),
            "total_requests": self.total_requests,
            "total_errors": self.total_errors,
            "ban_count": self.ban_count,
            "failed_pairs": failed
        }

        console.print(f"\n[green]✅ Fetch complete:[/green]")
        console.print(f"   Successful: {stats['successful']}/{stats['total_requested']}")
        console.print(f"   Total candles: {stats['total_candles']:,}")
        console.print(f"   Total requests: {stats['total_requests']}")
        console.print(f"   Errors: {stats['total_errors']}")

        if failed:
            console.print(f"\n[yellow]⚠️  Failed pairs ({len(failed)}):[/yellow]")
            for coin, tf in failed[:10]:  # Show first 10
                console.print(f"   - {coin} {tf}")

        return stats

    async def _store_ohlcv(self, conn: sqlite3.Connection, coin: str,
                          timeframe: str, data: List):
        """Store OHLCV data in SQLite database."""
        if not data:
            return

        df = pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['coin'] = coin
        df['timeframe'] = timeframe
        df['date'] = pd.to_datetime(df['timestamp'], unit='ms').dt.date

        # Batch insert
        df.to_sql('ohlcv', conn, if_exists='append', index=False, method='multi', chunksize=1000)


async def warm_cache(timerange: str, timeframes: List[str],
                    liquidity_threshold: float = 1_000_000,
                    db_path: str = "data/alchemist.db"):
    """
    Main function to warm cache with market data.

    Args:
        timerange: Date range like "20220101-20231231"
        timeframes: List of timeframes like ["1d", "4h", "1w"]
        liquidity_threshold: Minimum USD volume
        db_path: Path to SQLite database
    """
    start_str, end_str = timerange.split('-')
    start_date = datetime.strptime(start_str, '%Y%m%d')
    end_date = datetime.strptime(end_str, '%Y%m%d')
    since = int(start_date.timestamp() * 1000)

    console.print(f"\n[bold cyan]💾 Cache Warming: {start_str} to {end_str}[/bold cyan]")
    console.print(f"   Timeframes: {', '.join(timeframes)}")
    console.print(f"   Liquidity threshold: ${liquidity_threshold:,.0f}\n")

    # Initialize database
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS ohlcv (
            timestamp INTEGER,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume REAL,
            coin TEXT,
            timeframe TEXT,
            date TEXT
        )
    """)
    conn.commit()

    # Get liquid coins
    console.print("[cyan]📊 Building universe of liquid coins...[/cyan]")
    from utils.universe_builder import build_universe
    coins = build_universe(end_date, liquidity_threshold)
    console.print(f"[green]✅ Found {len(coins)} liquid coins[/green]\n")

    # Fetch data
    async with SafeBinanceFetcher() as fetcher:
        stats = await fetcher.fetch_all_timeframes(coins, timeframes, since, conn)

    # Create indexes for fast queries
    console.print("\n[cyan]📑 Creating database indexes...[/cyan]")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_coin_timeframe_date ON ohlcv(coin, timeframe, date)")
    conn.commit()
    conn.close()

    console.print("[bold green]✅ Cache warming complete![/bold green]\n")
    return stats


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Safe Binance data fetcher")
    parser.add_argument("--timerange", required=True, help="Date range like 20220101-20231231")
    parser.add_argument("--timeframes", nargs="+", default=["1d", "4h", "1w"], help="Timeframes to fetch")
    parser.add_argument("--liquidity", type=float, default=1_000_000, help="Liquidity threshold")
    parser.add_argument("--db", default="data/alchemist.db", help="Database path")

    args = parser.parse_args()

    # Run async function
    asyncio.run(warm_cache(
        timerange=args.timerange,
        timeframes=args.timeframes,
        liquidity_threshold=args.liquidity,
        db_path=args.db
    ))
