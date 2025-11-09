"""
Initialize SQLite and DuckDB databases for Alchemist Trading Lab v3.0.1
"""
import sqlite3
import duckdb
import os
from pathlib import Path

# Set up paths
BASE_DIR = Path(__file__).parent.parent.parent
DATA_DIR = BASE_DIR / "data"
CACHE_DIR = DATA_DIR / "cache"

# Create data directories if they don't exist
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Initialize SQLite database for OHLCV data
SQLITE_DB = DATA_DIR / "alchemist.db"
print(f"[DB] Initializing SQLite database: {SQLITE_DB}")

conn = sqlite3.connect(SQLITE_DB)
cursor = conn.cursor()

# Create OHLCV table
cursor.execute("""
CREATE TABLE IF NOT EXISTS ohlcv (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    symbol TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    timestamp INTEGER NOT NULL,
    open REAL NOT NULL,
    high REAL NOT NULL,
    low REAL NOT NULL,
    close REAL NOT NULL,
    volume REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(symbol, timeframe, timestamp)
)
""")

# Create index for faster queries
cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_ohlcv_symbol_timeframe_timestamp
ON ohlcv(symbol, timeframe, timestamp)
""")

# Create metadata table
cursor.execute("""
CREATE TABLE IF NOT EXISTS metadata (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()
print("[OK] SQLite database initialized")

# Initialize DuckDB for analytics
DUCKDB_FILE = DATA_DIR / "analytics.duckdb"
print(f"[DB] Initializing DuckDB database: {DUCKDB_FILE}")

duckdb_conn = duckdb.connect(str(DUCKDB_FILE))

# Create analytics tables
duckdb_conn.execute("""
CREATE TABLE IF NOT EXISTS backtest_results (
    id INTEGER PRIMARY KEY,
    run_id TEXT NOT NULL,
    symbol TEXT NOT NULL,
    strategy TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_trades INTEGER,
    winning_trades INTEGER,
    losing_trades INTEGER,
    profit_factor DOUBLE,
    sharpe_ratio DOUBLE,
    sortino_ratio DOUBLE,
    max_drawdown DOUBLE,
    total_return DOUBLE,
    parameters JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# Create optimization results table
duckdb_conn.execute("""
CREATE TABLE IF NOT EXISTS optimization_results (
    id INTEGER PRIMARY KEY,
    run_id TEXT NOT NULL,
    iteration INTEGER NOT NULL,
    parameters JSON NOT NULL,
    rapf DOUBLE,
    sharpe_ratio DOUBLE,
    sortino_ratio DOUBLE,
    max_drawdown DOUBLE,
    total_trades INTEGER,
    convergence_score DOUBLE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

duckdb_conn.close()
print("[OK] DuckDB database initialized")

# Verify database files exist
print("\n[INFO] Database Summary:")
print(f"  SQLite DB: {SQLITE_DB.stat().st_size / 1024:.2f} KB")
print(f"  DuckDB:    {DUCKDB_FILE.stat().st_size / 1024:.2f} KB")
print("\n[DONE] Database initialization complete!")
