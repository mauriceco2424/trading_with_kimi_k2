"""
Data Validation - Ensures OHLCV data quality

This validator checks for:
1. Missing data / gaps in timestamps
2. Duplicate candles
3. OHLC consistency (high >= open,close,low and low <= open,close,high)
4. Zero or negative values
5. Extreme price spikes (potential data errors)
6. Volume anomalies
"""

import sys
import sqlite3
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime, timedelta

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class DataValidator:
    """Validates OHLCV data quality"""

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.issues: List[Dict] = []

    def __del__(self):
        if hasattr(self, 'conn'):
            self.conn.close()

    def check_ohlc_consistency(self, symbol: str, timeframe: str) -> int:
        """
        Check that high/low are consistent with open/close

        Args:
            symbol: Trading pair
            timeframe: Timeframe (1d, 4h, etc.)

        Returns:
            Number of inconsistencies found
        """
        cursor = self.conn.cursor()

        # Check high >= max(open, close) and low <= min(open, close)
        cursor.execute("""
            SELECT timestamp, open, high, low, close
            FROM ohlcv
            WHERE symbol = ? AND timeframe = ?
            AND (high < open OR high < close OR low > open OR low > close)
        """, (symbol, timeframe))

        bad_candles = cursor.fetchall()

        if bad_candles:
            for timestamp, o, h, l, c in bad_candles:
                self.issues.append({
                    'type': 'OHLC_INCONSISTENT',
                    'symbol': symbol,
                    'timeframe': timeframe,
                    'timestamp': timestamp,
                    'message': f"High/Low inconsistent: O={o}, H={h}, L={l}, C={c}"
                })

        return len(bad_candles)

    def check_duplicates(self, symbol: str, timeframe: str) -> int:
        """
        Check for duplicate timestamps

        Args:
            symbol: Trading pair
            timeframe: Timeframe

        Returns:
            Number of duplicates found
        """
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT timestamp, COUNT(*) as count
            FROM ohlcv
            WHERE symbol = ? AND timeframe = ?
            GROUP BY timestamp
            HAVING count > 1
        """, (symbol, timeframe))

        duplicates = cursor.fetchall()

        if duplicates:
            for timestamp, count in duplicates:
                self.issues.append({
                    'type': 'DUPLICATE',
                    'symbol': symbol,
                    'timeframe': timeframe,
                    'timestamp': timestamp,
                    'message': f"Duplicate candle ({count} copies)"
                })

        return len(duplicates)

    def check_gaps(self, symbol: str, timeframe: str) -> int:
        """
        Check for missing candles / gaps in data

        Args:
            symbol: Trading pair
            timeframe: Timeframe

        Returns:
            Number of gaps found
        """
        cursor = self.conn.cursor()

        # Get all timestamps ordered
        cursor.execute("""
            SELECT timestamp
            FROM ohlcv
            WHERE symbol = ? AND timeframe = ?
            ORDER BY timestamp
        """, (symbol, timeframe))

        timestamps = [row[0] for row in cursor.fetchall()]

        if len(timestamps) < 2:
            return 0

        # Expected interval based on timeframe
        intervals = {
            '1m': 60,
            '5m': 300,
            '15m': 900,
            '1h': 3600,
            '4h': 14400,
            '1d': 86400,
            '1w': 604800,
        }

        expected_interval = intervals.get(timeframe, 86400)  # Default to 1 day

        gaps = 0
        for i in range(1, len(timestamps)):
            diff = timestamps[i] - timestamps[i-1]

            # Allow for small discrepancies (exchange issues, etc.)
            if diff > expected_interval * 1.5:
                gaps += 1
                self.issues.append({
                    'type': 'GAP',
                    'symbol': symbol,
                    'timeframe': timeframe,
                    'timestamp': timestamps[i-1],
                    'message': f"Gap of {diff/expected_interval:.1f}x expected interval"
                })

        return gaps

    def check_zero_negative(self, symbol: str, timeframe: str) -> int:
        """
        Check for zero or negative prices/volumes

        Args:
            symbol: Trading pair
            timeframe: Timeframe

        Returns:
            Number of issues found
        """
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT timestamp, open, high, low, close, volume
            FROM ohlcv
            WHERE symbol = ? AND timeframe = ?
            AND (open <= 0 OR high <= 0 OR low <= 0 OR close <= 0 OR volume < 0)
        """, (symbol, timeframe))

        bad_candles = cursor.fetchall()

        if bad_candles:
            for timestamp, o, h, l, c, v in bad_candles:
                self.issues.append({
                    'type': 'ZERO_NEGATIVE',
                    'symbol': symbol,
                    'timeframe': timeframe,
                    'timestamp': timestamp,
                    'message': f"Invalid values: O={o}, H={h}, L={l}, C={c}, V={v}"
                })

        return len(bad_candles)

    def check_extreme_moves(self, symbol: str, timeframe: str, threshold: float = 0.5) -> int:
        """
        Check for extreme price movements (potential errors)

        Args:
            symbol: Trading pair
            timeframe: Timeframe
            threshold: Maximum allowed price change (default 50%)

        Returns:
            Number of extreme moves found
        """
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT timestamp, open, close
            FROM ohlcv
            WHERE symbol = ? AND timeframe = ?
            ORDER BY timestamp
        """, (symbol, timeframe))

        candles = cursor.fetchall()

        extreme_moves = 0
        for i in range(1, len(candles)):
            prev_close = candles[i-1][2]
            curr_open = candles[i][1]

            if prev_close > 0:
                change = abs(curr_open - prev_close) / prev_close

                if change > threshold:
                    extreme_moves += 1
                    self.issues.append({
                        'type': 'EXTREME_MOVE',
                        'symbol': symbol,
                        'timeframe': timeframe,
                        'timestamp': candles[i][0],
                        'message': f"Price jump of {change*100:.1f}% (prev={prev_close}, curr={curr_open})"
                    })

        return extreme_moves

    def validate_symbol(self, symbol: str, timeframe: str) -> Dict[str, int]:
        """
        Run all validations for a symbol

        Args:
            symbol: Trading pair
            timeframe: Timeframe

        Returns:
            Dictionary of issue counts
        """
        print(f"[CHECK] {symbol} {timeframe}")

        results = {
            'ohlc_issues': self.check_ohlc_consistency(symbol, timeframe),
            'duplicates': self.check_duplicates(symbol, timeframe),
            'gaps': self.check_gaps(symbol, timeframe),
            'zero_negative': self.check_zero_negative(symbol, timeframe),
            'extreme_moves': self.check_extreme_moves(symbol, timeframe),
        }

        total_issues = sum(results.values())

        if total_issues == 0:
            print(f"  [PASS] No issues found")
        else:
            print(f"  [WARN] {total_issues} issues found")
            for issue_type, count in results.items():
                if count > 0:
                    print(f"    - {issue_type}: {count}")

        return results

    def get_all_symbols(self) -> List[Tuple[str, str]]:
        """
        Get all unique symbol/timeframe combinations in database

        Returns:
            List of (symbol, timeframe) tuples
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT DISTINCT symbol, timeframe
            FROM ohlcv
            ORDER BY symbol, timeframe
        """)
        return cursor.fetchall()


def run_validation_suite():
    """Run the complete data validation suite"""

    print("="*60)
    print("DATA VALIDATION SUITE")
    print("="*60)

    db_path = Path(__file__).parent.parent.parent / "data" / "alchemist.db"

    if not db_path.exists():
        print("\n[ERROR] Database not found:", db_path)
        print("[ACTION] Run init_db.py first to create the database")
        return False

    validator = DataValidator(db_path)

    # Get all symbols in database
    symbols = validator.get_all_symbols()

    if not symbols:
        print("\n[WARN] No data found in database")
        print("[INFO] Run test_data_fetcher.py to populate with test data")
        return True

    print(f"\n[INFO] Found {len(symbols)} symbol/timeframe combinations\n")

    all_results = {}
    total_issues = 0

    for symbol, timeframe in symbols:
        results = validator.validate_symbol(symbol, timeframe)
        all_results[(symbol, timeframe)] = results
        total_issues += sum(results.values())

    # Print detailed issues
    if validator.issues:
        print("\n" + "="*60)
        print("DETAILED ISSUES")
        print("="*60)

        for issue in validator.issues[:20]:  # Show first 20
            print(f"\n[{issue['type']}] {issue['symbol']} {issue['timeframe']}")
            print(f"  Timestamp: {issue['timestamp']}")
            print(f"  {issue['message']}")

        if len(validator.issues) > 20:
            print(f"\n... and {len(validator.issues) - 20} more issues")

    # Summary
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)
    print(f"Symbols checked: {len(symbols)}")
    print(f"Total issues: {total_issues}")

    if total_issues == 0:
        print("\n[RESULT] ALL DATA PASSED - No issues detected")
        return True
    else:
        print(f"\n[RESULT] FAILED - Found {total_issues} data quality issues")
        print("[ACTION] Review and fix data before running backtests")
        return False


if __name__ == "__main__":
    success = run_validation_suite()
    sys.exit(0 if success else 1)
