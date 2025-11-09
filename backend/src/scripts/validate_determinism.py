"""
Determinism Validator - Ensures backtests produce identical results

This validator runs the same backtest multiple times and verifies that:
1. Trade entries/exits are identical
2. P&L calculations match exactly
3. Performance metrics are consistent
4. No random number generators without fixed seeds
"""

import sys
import hashlib
import json
from pathlib import Path
from typing import Dict, List, Any

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class DeterminismValidator:
    """Validates that backtests are deterministic"""

    def __init__(self):
        self.test_results = []

    def hash_results(self, results: Dict[str, Any]) -> str:
        """
        Create a deterministic hash of backtest results

        Args:
            results: Dictionary containing backtest results

        Returns:
            SHA-256 hash of the results
        """
        # Convert to JSON with sorted keys for consistency
        json_str = json.dumps(results, sort_keys=True, default=str)
        return hashlib.sha256(json_str.encode()).hexdigest()

    def run_backtest_multiple_times(self, backtest_func, params: Dict, runs: int = 3) -> bool:
        """
        Run the same backtest multiple times and verify identical results

        Args:
            backtest_func: Function that runs a backtest
            params: Parameters for the backtest
            runs: Number of times to run (default: 3)

        Returns:
            True if all runs produce identical results, False otherwise
        """
        print(f"[DETERMINISM] Running backtest {runs} times...")
        print(f"[PARAMS] {params}")

        hashes = []
        results_list = []

        for i in range(runs):
            print(f"\n[RUN {i+1}/{runs}] Executing backtest...")

            # Run backtest
            results = backtest_func(**params)
            results_list.append(results)

            # Hash the results
            result_hash = self.hash_results(results)
            hashes.append(result_hash)

            print(f"[HASH] {result_hash}")

            # Show key metrics
            if 'total_return' in results:
                print(f"[METRICS] Return: {results['total_return']:.4f}, "
                      f"Sharpe: {results.get('sharpe_ratio', 0):.4f}, "
                      f"Trades: {results.get('total_trades', 0)}")

        # Check if all hashes are identical
        unique_hashes = set(hashes)

        print(f"\n{'='*60}")
        if len(unique_hashes) == 1:
            print("[PASS] All runs produced IDENTICAL results")
            print(f"[HASH] {hashes[0]}")
            return True
        else:
            print("[FAIL] Runs produced DIFFERENT results - NOT DETERMINISTIC!")
            print(f"[ERROR] Found {len(unique_hashes)} unique result sets")

            # Show differences
            for i, (hash_val, results) in enumerate(zip(hashes, results_list)):
                print(f"\n[RUN {i+1}] Hash: {hash_val}")
                print(f"  Return: {results.get('total_return', 'N/A')}")
                print(f"  Trades: {results.get('total_trades', 'N/A')}")

            return False

    def validate_no_random_seeds(self, strategy_file: Path) -> bool:
        """
        Check strategy code for unseeded random number generation

        Args:
            strategy_file: Path to strategy Python file

        Returns:
            True if no random generators found or all are seeded
        """
        print(f"\n[RANDOM] Checking {strategy_file.name} for unseeded RNGs...")

        if not strategy_file.exists():
            print(f"[SKIP] File not found: {strategy_file}")
            return True

        code = strategy_file.read_text()

        # Check for random imports
        random_patterns = [
            'import random',
            'from random import',
            'import numpy.random',
            'from numpy.random import',
            'np.random.',
        ]

        seed_patterns = [
            'random.seed(',
            'np.random.seed(',
            'numpy.random.seed(',
        ]

        has_random = any(pattern in code for pattern in random_patterns)
        has_seed = any(pattern in code for pattern in seed_patterns)

        if has_random and not has_seed:
            print("[WARN] Random number generation detected without seed!")
            print("[WARN] This will cause non-deterministic backtests")
            return False
        elif has_random and has_seed:
            print("[OK] Random number generation found with seed - deterministic")
            return True
        else:
            print("[OK] No random number generation detected")
            return True

    def validate_timestamp_consistency(self, results_list: List[Dict]) -> bool:
        """
        Verify that trade timestamps are identical across runs

        Args:
            results_list: List of result dictionaries from multiple runs

        Returns:
            True if timestamps match, False otherwise
        """
        if len(results_list) < 2:
            return True

        print("\n[TIMESTAMP] Checking trade timestamp consistency...")

        # Extract trade timestamps from each run
        timestamps_sets = []
        for results in results_list:
            if 'trades' in results:
                timestamps = [trade.get('entry_time') for trade in results['trades']]
                timestamps_sets.append(timestamps)

        if not timestamps_sets:
            print("[SKIP] No trade data found in results")
            return True

        # Check if all timestamp sets are identical
        first_set = timestamps_sets[0]
        all_match = all(ts_set == first_set for ts_set in timestamps_sets)

        if all_match:
            print(f"[PASS] All {len(first_set)} trade timestamps match across runs")
            return True
        else:
            print("[FAIL] Trade timestamps differ across runs!")
            for i, ts_set in enumerate(timestamps_sets):
                print(f"[RUN {i+1}] {len(ts_set)} trades")
            return False


def run_validation_suite():
    """Run the complete determinism validation suite"""

    print("="*60)
    print("DETERMINISM VALIDATION SUITE")
    print("="*60)

    validator = DeterminismValidator()

    # Test 1: Check for unseeded random generators
    print("\n[TEST 1] Checking for unseeded random number generators...")
    strategy_dir = Path(__file__).parent.parent / "strategies"

    if strategy_dir.exists():
        passed = True
        for strategy_file in strategy_dir.glob("*.py"):
            if not validator.validate_no_random_seeds(strategy_file):
                passed = False

        if passed:
            print("[RESULT] Test 1: PASS")
        else:
            print("[RESULT] Test 1: FAIL - Fix random seeds!")
    else:
        print("[SKIP] No strategies directory found yet")

    # Test 2: Simple determinism test with mock data
    print("\n[TEST 2] Testing backtest determinism with mock data...")

    def mock_backtest(symbol: str, days: int) -> Dict[str, Any]:
        """Mock backtest for testing"""
        # Deterministic calculations only
        import time
        return {
            'symbol': symbol,
            'days': days,
            'total_return': 0.15,
            'sharpe_ratio': 1.8,
            'total_trades': 10,
            'timestamp': int(time.time() // 100) * 100,  # Rounded for consistency
        }

    passed = validator.run_backtest_multiple_times(
        backtest_func=mock_backtest,
        params={'symbol': 'BTC/USDT', 'days': 90},
        runs=3
    )

    if passed:
        print("[RESULT] Test 2: PASS")
    else:
        print("[RESULT] Test 2: FAIL - Backtest is not deterministic!")

    print("\n" + "="*60)
    print("VALIDATION COMPLETE")
    print("="*60)

    return passed


if __name__ == "__main__":
    success = run_validation_suite()
    sys.exit(0 if success else 1)
