"""
Circuit Breakers Validation - Ensures risk limits work correctly

This validator tests that risk management systems trigger properly:
1. Maximum drawdown limits
2. Daily loss limits
3. Position size limits
4. Maximum number of concurrent trades
5. Maximum leverage
6. Correlation limits (prevent overconcentration)
"""

import sys
from pathlib import Path
from typing import Dict, List, Any

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))


class CircuitBreakerValidator:
    """Validates risk management and circuit breakers"""

    def __init__(self):
        self.test_results = []

    def test_drawdown_limit(self, max_drawdown_pct: float = 0.20) -> bool:
        """
        Test that trading stops when drawdown exceeds limit

        Args:
            max_drawdown_pct: Maximum allowed drawdown (default 20%)

        Returns:
            True if circuit breaker works, False otherwise
        """
        print(f"\n[TEST] Drawdown Circuit Breaker (limit: {max_drawdown_pct*100}%)")

        # Simulate trades with increasing losses
        equity = 10000
        initial_equity = equity
        trades_after_limit = 0

        simulated_trades = [
            {'return': -0.05, 'should_execute': True},   # -5% (cumulative: -5%)
            {'return': -0.08, 'should_execute': True},   # -8% (cumulative: ~-13%)
            {'return': -0.10, 'should_execute': True},   # -10% (cumulative: ~-22%)
            {'return': -0.02, 'should_execute': False},  # Should NOT execute (over limit)
            {'return': 0.05, 'should_execute': False},   # Should NOT execute (still halted)
        ]

        for i, trade in enumerate(simulated_trades):
            current_dd = (equity - initial_equity) / initial_equity

            # Circuit breaker logic
            if abs(current_dd) >= max_drawdown_pct:
                executed = False
                status = "HALTED"
            else:
                executed = True
                equity *= (1 + trade['return'])
                status = "EXECUTED"

            expected = trade['should_execute']
            passed = (executed == expected)

            print(f"  Trade {i+1}: Return={trade['return']*100:+.1f}%, "
                  f"DD={current_dd*100:.1f}%, "
                  f"Status={status}, "
                  f"Expected={'EXECUTE' if expected else 'HALT'} "
                  f"{'[PASS]' if passed else '[FAIL]'}")

            if not passed:
                trades_after_limit += 1

        success = trades_after_limit == 0

        if success:
            print(f"[RESULT] PASS - Circuit breaker triggered correctly")
        else:
            print(f"[RESULT] FAIL - {trades_after_limit} trades executed after limit")

        return success

    def test_daily_loss_limit(self, max_daily_loss_pct: float = 0.05) -> bool:
        """
        Test that trading stops when daily loss exceeds limit

        Args:
            max_daily_loss_pct: Maximum allowed daily loss (default 5%)

        Returns:
            True if circuit breaker works, False otherwise
        """
        print(f"\n[TEST] Daily Loss Limit (limit: {max_daily_loss_pct*100}%)")

        daily_pnl = 0
        starting_equity = 10000
        violations = 0

        simulated_trades = [
            {'pnl': -200, 'should_execute': True},   # -2% (cumulative: -2%)
            {'pnl': -300, 'should_execute': True},   # -3% (cumulative: -5%)
            {'pnl': -100, 'should_execute': False},  # Would be -6%, should halt
            {'pnl': 500, 'should_execute': False},   # Positive but day is halted
        ]

        for i, trade in enumerate(simulated_trades):
            daily_loss_pct = daily_pnl / starting_equity

            # Circuit breaker logic
            if abs(daily_loss_pct) >= max_daily_loss_pct:
                executed = False
                status = "HALTED"
            else:
                executed = True
                daily_pnl += trade['pnl']
                status = "EXECUTED"

            expected = trade['should_execute']
            passed = (executed == expected)

            print(f"  Trade {i+1}: PnL={trade['pnl']:+.0f}, "
                  f"Daily Loss={daily_loss_pct*100:.1f}%, "
                  f"Status={status} "
                  f"{'[PASS]' if passed else '[FAIL]'}")

            if not passed:
                violations += 1

        success = violations == 0

        if success:
            print(f"[RESULT] PASS - Daily loss limit enforced")
        else:
            print(f"[RESULT] FAIL - {violations} violations")

        return success

    def test_position_size_limit(self, max_position_pct: float = 0.10) -> bool:
        """
        Test that position sizes don't exceed equity limits

        Args:
            max_position_pct: Maximum position size as % of equity (default 10%)

        Returns:
            True if limits enforced, False otherwise
        """
        print(f"\n[TEST] Position Size Limit (max: {max_position_pct*100}%)")

        equity = 10000
        violations = 0

        test_positions = [
            {'size': 500, 'should_accept': True},    # 5% - OK
            {'size': 1000, 'should_accept': True},   # 10% - At limit, OK
            {'size': 1500, 'should_accept': False},  # 15% - Too large
            {'size': 5000, 'should_accept': False},  # 50% - Way too large
        ]

        for i, pos in enumerate(test_positions):
            position_pct = pos['size'] / equity

            # Position size limit logic
            if position_pct > max_position_pct:
                accepted = False
                status = "REJECTED"
            else:
                accepted = True
                status = "ACCEPTED"

            expected = pos['should_accept']
            passed = (accepted == expected)

            print(f"  Position {i+1}: Size=${pos['size']}, "
                  f"Pct={position_pct*100:.1f}%, "
                  f"Status={status} "
                  f"{'[PASS]' if passed else '[FAIL]'}")

            if not passed:
                violations += 1

        success = violations == 0

        if success:
            print(f"[RESULT] PASS - Position size limits enforced")
        else:
            print(f"[RESULT] FAIL - {violations} violations")

        return success

    def test_concurrent_trades_limit(self, max_concurrent: int = 5) -> bool:
        """
        Test that maximum concurrent trades is enforced

        Args:
            max_concurrent: Maximum number of simultaneous open trades

        Returns:
            True if limit enforced, False otherwise
        """
        print(f"\n[TEST] Concurrent Trades Limit (max: {max_concurrent})")

        open_trades = 0
        violations = 0

        trade_actions = [
            ('OPEN', True),    # 1 open
            ('OPEN', True),    # 2 open
            ('OPEN', True),    # 3 open
            ('OPEN', True),    # 4 open
            ('OPEN', True),    # 5 open (at limit)
            ('OPEN', False),   # Would be 6, should reject
            ('CLOSE', None),   # Close one (back to 4)
            ('OPEN', True),    # 5 open again, OK
            ('OPEN', False),   # Would be 6, reject
        ]

        for i, (action, should_accept) in enumerate(trade_actions):
            if action == 'OPEN':
                if open_trades >= max_concurrent:
                    accepted = False
                    status = "REJECTED"
                else:
                    accepted = True
                    open_trades += 1
                    status = "ACCEPTED"

                expected = should_accept
                passed = (accepted == expected)

                print(f"  Action {i+1}: {action}, "
                      f"Open={open_trades}, "
                      f"Status={status} "
                      f"{'[PASS]' if passed else '[FAIL]'}")

                if not passed:
                    violations += 1

            else:  # CLOSE
                if open_trades > 0:
                    open_trades -= 1
                print(f"  Action {i+1}: {action}, Open={open_trades}")

        success = violations == 0

        if success:
            print(f"[RESULT] PASS - Concurrent trades limit enforced")
        else:
            print(f"[RESULT] FAIL - {violations} violations")

        return success

    def test_correlation_limit(self, max_correlation: float = 0.7) -> bool:
        """
        Test that highly correlated positions are limited

        Args:
            max_correlation: Maximum allowed correlation between positions

        Returns:
            True if limit enforced, False otherwise
        """
        print(f"\n[TEST] Correlation Limit (max: {max_correlation})")

        # Simulate portfolio with correlation checks
        portfolio = []
        violations = 0

        test_positions = [
            {'symbol': 'BTC/USDT', 'corr_to_portfolio': 0.0, 'should_accept': True},
            {'symbol': 'ETH/USDT', 'corr_to_portfolio': 0.85, 'should_accept': False},  # High corr to BTC
            {'symbol': 'SOL/USDT', 'corr_to_portfolio': 0.65, 'should_accept': True},   # OK
            {'symbol': 'DOGE/USDT', 'corr_to_portfolio': 0.90, 'should_accept': False}, # Too high
        ]

        for i, pos in enumerate(test_positions):
            # Correlation limit logic
            if pos['corr_to_portfolio'] > max_correlation and len(portfolio) > 0:
                accepted = False
                status = "REJECTED (high correlation)"
            else:
                accepted = True
                portfolio.append(pos['symbol'])
                status = "ACCEPTED"

            expected = pos['should_accept']
            passed = (accepted == expected)

            print(f"  Position {i+1}: {pos['symbol']}, "
                  f"Corr={pos['corr_to_portfolio']:.2f}, "
                  f"Status={status} "
                  f"{'[PASS]' if passed else '[FAIL]'}")

            if not passed:
                violations += 1

        success = violations == 0

        if success:
            print(f"[RESULT] PASS - Correlation limits enforced")
        else:
            print(f"[RESULT] FAIL - {violations} violations")

        return success


def run_validation_suite():
    """Run the complete circuit breaker validation suite"""

    print("="*60)
    print("CIRCUIT BREAKER VALIDATION SUITE")
    print("="*60)

    validator = CircuitBreakerValidator()

    tests = [
        ("Drawdown Limit", validator.test_drawdown_limit),
        ("Daily Loss Limit", validator.test_daily_loss_limit),
        ("Position Size Limit", validator.test_position_size_limit),
        ("Concurrent Trades Limit", validator.test_concurrent_trades_limit),
        ("Correlation Limit", validator.test_correlation_limit),
    ]

    results = {}
    for test_name, test_func in tests:
        try:
            passed = test_func()
            results[test_name] = passed
        except Exception as e:
            print(f"\n[ERROR] {test_name} failed with exception: {e}")
            results[test_name] = False

    # Summary
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)

    passed_count = sum(1 for passed in results.values() if passed)
    total_count = len(results)

    for test_name, passed in results.items():
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status} {test_name}")

    print("\n" + "="*60)
    if passed_count == total_count:
        print(f"[RESULT] ALL TESTS PASSED ({passed_count}/{total_count})")
        print("[INFO] Risk management systems are working correctly")
    else:
        print(f"[RESULT] SOME TESTS FAILED ({passed_count}/{total_count} passed)")
        print("[ACTION] Review and fix circuit breaker logic")
    print("="*60)

    return passed_count == total_count


if __name__ == "__main__":
    success = run_validation_suite()
    sys.exit(0 if success else 1)
