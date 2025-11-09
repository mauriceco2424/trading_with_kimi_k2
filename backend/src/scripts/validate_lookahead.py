"""
Lookahead Bias Validator - Detects forward-looking bias in strategy code

This validator uses AST (Abstract Syntax Tree) analysis to detect:
1. Future data access (using future candles before they're available)
2. Index errors that peek ahead (df.iloc[i+1] when i is current)
3. Shift operations without proper lag
4. Rolling windows that include future data
"""

import ast
import sys
from pathlib import Path
from typing import List, Tuple, Set


class LookaheadDetector(ast.NodeVisitor):
    """AST visitor that detects potential lookahead bias"""

    def __init__(self):
        self.issues: List[Tuple[int, str, str]] = []
        self.current_loop_var: Set[str] = set()
        self.in_loop = False

    def visit_For(self, node: ast.For) -> None:
        """Track for loop variables"""
        old_in_loop = self.in_loop
        old_loop_vars = self.current_loop_var.copy()

        self.in_loop = True

        # Track the loop variable
        if isinstance(node.target, ast.Name):
            self.current_loop_var.add(node.target.id)

        self.generic_visit(node)

        self.in_loop = old_in_loop
        self.current_loop_var = old_loop_vars

    def visit_Subscript(self, node: ast.Subscript) -> None:
        """Check for forward indexing in subscripts"""

        if isinstance(node.slice, ast.BinOp):
            # Check for i+1, i+2, etc. (forward looking)
            if isinstance(node.slice.op, ast.Add):
                left = node.slice.left
                right = node.slice.right

                # Check if left side is loop variable and right is positive constant
                if isinstance(left, ast.Name) and left.id in self.current_loop_var:
                    if isinstance(right, ast.Constant) and isinstance(right.value, int):
                        if right.value > 0:
                            self.issues.append((
                                node.lineno,
                                "LOOKAHEAD",
                                f"Forward indexing detected: {left.id}+{right.value} accesses future data"
                            ))

        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        """Check for suspicious function calls"""

        # Check for rolling/shift operations
        if isinstance(node.func, ast.Attribute):
            func_name = node.func.attr

            # rolling() without proper window
            if func_name == 'rolling':
                if node.args and isinstance(node.args[0], ast.Constant):
                    window = node.args[0].value
                    # Check if center=True which includes future data
                    for keyword in node.keywords:
                        if keyword.arg == 'center' and isinstance(keyword.value, ast.Constant):
                            if keyword.value.value is True:
                                self.issues.append((
                                    node.lineno,
                                    "LOOKAHEAD",
                                    f"rolling(window={window}, center=True) uses future data"
                                ))

            # shift() with negative values (brings future data to present)
            elif func_name == 'shift':
                if node.args and isinstance(node.args[0], ast.UnaryOp):
                    if isinstance(node.args[0].op, ast.USub):  # Negative sign
                        self.issues.append((
                            node.lineno,
                            "LOOKAHEAD",
                            "shift() with negative value brings future data to present"
                        ))

            # diff() without proper lag
            elif func_name == 'diff':
                if not node.args:  # diff() without arguments defaults to 1 period back (OK)
                    pass
                elif isinstance(node.args[0], ast.Constant) and node.args[0].value < 0:
                    self.issues.append((
                        node.lineno,
                        "LOOKAHEAD",
                        "diff() with negative periods uses future data"
                    ))

        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare) -> None:
        """Check for comparisons that might use future data"""

        # Look for high/low comparisons over future windows
        if isinstance(node.left, ast.Call):
            if isinstance(node.left.func, ast.Attribute):
                func_name = node.left.func.attr

                # max() or min() over future periods
                if func_name in ['max', 'min']:
                    # This is a heuristic - might need refinement
                    pass

        self.generic_visit(node)


def validate_strategy_file(file_path: Path) -> Tuple[bool, List[Tuple[int, str, str]]]:
    """
    Validate a strategy file for lookahead bias

    Args:
        file_path: Path to Python strategy file

    Returns:
        Tuple of (passed, list of issues)
    """
    if not file_path.exists():
        return True, []

    try:
        code = file_path.read_text()
        tree = ast.parse(code, filename=str(file_path))

        detector = LookaheadDetector()
        detector.visit(tree)

        return len(detector.issues) == 0, detector.issues

    except SyntaxError as e:
        return False, [(e.lineno or 0, "SYNTAX", f"Syntax error: {e.msg}")]
    except Exception as e:
        return False, [(0, "ERROR", f"Failed to parse: {str(e)}")]


def check_common_patterns(file_path: Path) -> List[Tuple[int, str, str]]:
    """
    Check for common lookahead patterns using simple text search

    Args:
        file_path: Path to Python strategy file

    Returns:
        List of issues found
    """
    if not file_path.exists():
        return []

    issues = []
    code = file_path.read_text()
    lines = code.split('\n')

    dangerous_patterns = [
        ('iloc[i+', 'Forward indexing'),
        ('iloc[idx+', 'Forward indexing'),
        ('.shift(-', 'Negative shift (future data)'),
        ('center=True', 'Centered rolling window'),
        ('[i+1]', 'Forward array access'),
        ('[idx+1]', 'Forward array access'),
        ('future', 'Variable name suggests future data'),
        ('lookahead', 'Variable name suggests lookahead'),
    ]

    for line_no, line in enumerate(lines, 1):
        for pattern, description in dangerous_patterns:
            if pattern in line and not line.strip().startswith('#'):
                issues.append((line_no, "PATTERN", f"{description}: {pattern}"))

    return issues


def run_validation_suite():
    """Run the complete lookahead validation suite"""

    print("="*60)
    print("LOOKAHEAD BIAS VALIDATION SUITE")
    print("="*60)

    strategy_dir = Path(__file__).parent.parent / "strategies"

    if not strategy_dir.exists():
        print("\n[SKIP] No strategies directory found yet")
        print("[INFO] This test will run once strategies are implemented")
        return True

    all_passed = True
    total_issues = 0

    # Check all strategy files
    strategy_files = list(strategy_dir.glob("*.py"))

    if not strategy_files:
        print("\n[SKIP] No strategy files found in", strategy_dir)
        print("[INFO] This test will run once strategies are implemented")
        return True

    for strategy_file in strategy_files:
        print(f"\n[CHECK] {strategy_file.name}")
        print("-" * 60)

        # AST-based validation
        passed, ast_issues = validate_strategy_file(strategy_file)

        # Pattern-based validation
        pattern_issues = check_common_patterns(strategy_file)

        all_issues = ast_issues + pattern_issues

        if all_issues:
            all_passed = False
            total_issues += len(all_issues)

            print(f"[FAIL] Found {len(all_issues)} potential lookahead issues:\n")

            for line_no, severity, message in all_issues:
                print(f"  Line {line_no}: [{severity}] {message}")
        else:
            print("[PASS] No lookahead bias detected")

    print("\n" + "="*60)
    if all_passed:
        print("[RESULT] ALL STRATEGIES PASS - No lookahead bias detected")
    else:
        print(f"[RESULT] FAILED - Found {total_issues} potential issues")
        print("[ACTION] Review and fix flagged code before running backtests")
    print("="*60)

    return all_passed


if __name__ == "__main__":
    success = run_validation_suite()
    sys.exit(0 if success else 1)
