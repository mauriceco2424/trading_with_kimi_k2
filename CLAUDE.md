# 🧪 Alchemist Trading Lab v3.0.1 - Complete Implementation Guide

**Master Blueprint for AI Agent / Developer Implementation**

> This document contains the complete specification for building a production-ready, GPU-accelerated cryptocurrency trading strategy optimizer with web UI, from scratch.

---

## 📊 Project Status Dashboard

### Current Completion: 15%

| Component | Status | Files | Lines | Priority |
|-----------|--------|-------|-------|----------|
| ✅ Core Optimizer | COMPLETE | 1 | 583 | CRITICAL |
| ✅ Data Fetcher | COMPLETE | 1 | 385 | CRITICAL |
| ✅ Documentation | COMPLETE | 1 | 850 | HIGH |
| ⚠️ Build Script | PARTIAL | 1 | 139 | CRITICAL |
| ❌ Backend API | NOT STARTED | 8 | ~800 | CRITICAL |
| ❌ CLI Tool | NOT STARTED | 1 | ~200 | HIGH |
| ❌ Frontend UI | NOT STARTED | 15 | ~1200 | HIGH |
| ❌ Trading Strategy | NOT STARTED | 1 | ~150 | CRITICAL |
| ❌ Helper Utils | NOT STARTED | 7 | ~400 | MEDIUM |
| ❌ Docker Setup | NOT STARTED | 4 | ~200 | MEDIUM |
| ❌ Validation Scripts | NOT STARTED | 5 | ~250 | HIGH |

**Total:** 49 files, ~4,800 lines of code needed

---

## 🎯 Executive Summary

### What Is This Project?

Alchemist Trading Lab v3.0.1 is a **GPU-accelerated cryptocurrency trading strategy backtesting and optimization system** with:

- **CMA-ES Optimizer**: Evolutionary algorithm for parameter optimization
- **GPU Surrogate Model**: 80% of evaluations run on GPU in milliseconds
- **Safe Data Fetching**: Async parallel with Binance rate limiting (8 req/sec)
- **Robustness Testing**: Parameter sensitivity, regime analysis, Monte Carlo, walk-forward
- **Web Dashboard**: Real-time monitoring with React + WebSocket
- **Production Ready**: Docker, audit logging, JWT auth, Prometheus metrics

### Performance Targets

| Metric | Target | vs v3.0 Original |
|--------|--------|------------------|
| Full Backtest | 40 minutes | 3-4.5x faster |
| Data Fetching (100 coins) | 37 seconds | 2.4x faster |
| CMA-ES Iteration | 30 seconds | 10x faster |
| Surrogate Training | 5 minutes | 6x faster |
| Ban Risk | 0% | Safer |

### Technology Stack

**Backend:**
- Python 3.11+, FastAPI, Celery, Redis, SQLite/DuckDB
- CMA-ES, cuML (GPU), ccxt, Freqtrade
- Prometheus, PyJWT, asyncio

**Frontend:**
- React 18, Vite 4, Recharts, Axios, TailwindCSS

**Infrastructure:**
- Docker, docker-compose, nvidia-docker2
- CUDA 12.x, cuDNN 8.x (for GPU)

**Development:**
- Rich (CLI), Typer, pytest

---

## 📁 Complete File Structure

```
alchemist-lab-v3.0.1/
│
├── .env                                    # ✅ Need to create (environment variables)
├── docker-compose.yml                      # ❌ Need to create
├── README.md                               # ✅ EXISTS (README_v3.0.1.md)
├── CLAUDE.md                               # ✅ THIS FILE
│
├── backend/
│   ├── requirements.txt                    # ⚠️ Spec exists in build script
│   ├── Dockerfile                          # ❌ Need to create
│   │
│   ├── src/
│   │   ├── __init__.py                     # ❌ Empty file
│   │   ├── main.py                         # ❌ FastAPI server (CRITICAL)
│   │   ├── cli.py                          # ❌ CLI tool (HIGH)
│   │   ├── optimizer.py                    # ✅ EXISTS (optimizer_v3.0.1.py)
│   │   │
│   │   ├── strategies/
│   │   │   ├── __init__.py                 # ❌ Empty file
│   │   │   └── hibernation_awakening.py    # ❌ Freqtrade strategy (CRITICAL)
│   │   │
│   │   ├── utils/
│   │   │   ├── __init__.py                 # ❌ Empty file
│   │   │   ├── universe_builder.py         # ❌ Coin filtering (HIGH)
│   │   │   ├── cache_warmer.py             # ✅ EXISTS (safe_data_fetcher.py)
│   │   │   └── init_db.py                  # ❌ Database setup (HIGH)
│   │   │
│   │   └── scripts/
│   │       ├── __init__.py                 # ❌ Empty file
│   │       ├── validate_determinism.py     # ❌ Validation (MEDIUM)
│   │       ├── validate_lookahead.py       # ❌ Validation (MEDIUM)
│   │       ├── validate_data.py            # ❌ Validation (MEDIUM)
│   │       ├── validate_circuit_breakers.py # ❌ Validation (MEDIUM)
│   │       └── validate_meta_bounds.py     # ❌ Validation (MEDIUM)
│   │
│   ├── config/
│   │   ├── meta.json                       # ⚠️ Spec exists in build script
│   │   ├── strategy.json                   # ⚠️ Spec exists in build script
│   │   └── prometheus.yml                  # ⚠️ Spec exists in build script
│   │
│   ├── data/
│   │   ├── alchemist.db                    # 🔄 Created at runtime
│   │   ├── models/                         # 🔄 Created at runtime
│   │   └── audit/                          # 🔄 Created at runtime
│   │
│   ├── reports/                            # 🔄 Created at runtime
│   └── logs/                               # 🔄 Created at runtime
│
├── frontend/
│   ├── package.json                        # ❌ Need to create
│   ├── vite.config.js                      # ❌ Need to create
│   ├── index.html                          # ❌ Need to create
│   ├── Dockerfile                          # ❌ Need to create
│   │
│   └── src/
│       ├── main.jsx                        # ❌ Entry point
│       ├── App.jsx                         # ❌ Root component
│       │
│       ├── pages/
│       │   └── Dashboard.jsx               # ❌ Main dashboard page
│       │
│       ├── components/
│       │   ├── ConfigurationPanel.jsx      # ❌ UI component
│       │   ├── ProgressLogs.jsx            # ❌ UI component
│       │   ├── GPUMonitor.jsx              # ❌ UI component
│       │   ├── MetricsSummary.jsx          # ❌ UI component
│       │   ├── ResultsSummary.jsx          # ❌ UI component
│       │   ├── RegimeAnalysis.jsx          # ❌ UI component
│       │   ├── EquityCurveChart.jsx        # ❌ UI component
│       │   └── TradeListTable.jsx          # ❌ UI component
│       │
│       └── styles/
│           ├── design-system.css           # ❌ Design tokens
│           └── tailwind.css                # ❌ Utility CSS
│
└── scripts/
    └── build.sh                            # ⚠️ Partial (build_v3.0.1_optimized.sh)
```

**Legend:**
- ✅ Complete and ready
- ⚠️ Specification exists but file not created
- ❌ Not started
- 🔄 Generated at runtime

---

## 🚀 Implementation Phases - SESSION CHECKLIST

### SESSION 1: Backend Core Setup (Est. 2-3 hours)

**Goal:** Create FastAPI server, Celery workers, and database layer

#### Checklist - Backend Foundation

- [ ] **TASK 1.1**: Create `backend/src/__init__.py` (empty file)
- [ ] **TASK 1.2**: Create `backend/src/main.py` - FastAPI server
  - [ ] Import FastAPI, Celery, Redis, SQLite
  - [ ] Define REST API endpoints (/api/backtest, /api/dry-run, /health)
  - [ ] Implement WebSocket endpoint (/ws/logs)
  - [ ] Set up Prometheus metrics
  - [ ] Add CORS middleware
  - [ ] Create Celery task definitions
  - [ ] Test: `uvicorn src.main:app --reload` starts server
  - [ ] Verify: http://localhost:8000/docs shows API docs

- [ ] **TASK 1.3**: Create `backend/src/utils/init_db.py` - Database initialization
  - [ ] Create SQLite tables (backtests, parameters_history, ohlcv, dry_runs)
  - [ ] Create DuckDB connection helper
  - [ ] Add indexes for performance
  - [ ] Test: Run script creates data/alchemist.db
  - [ ] Verify: Tables exist with correct schema

- [ ] **TASK 1.4**: Move existing files into project structure
  - [ ] Copy optimizer_v3.0.1.py → backend/src/optimizer.py
  - [ ] Copy safe_data_fetcher.py → backend/src/utils/cache_warmer.py
  - [ ] Update import paths in both files
  - [ ] Test: `python -c "from src.optimizer import AdaptiveOptimizer"` works

- [ ] **TASK 1.5**: Create configuration files
  - [ ] Create backend/config/meta.json (from build script spec)
  - [ ] Create backend/config/strategy.json (from build script spec)
  - [ ] Create backend/config/prometheus.yml (from build script spec)
  - [ ] Create .env file with API keys and secrets
  - [ ] Test: Config files parse correctly

- [ ] **TASK 1.6**: Create requirements.txt
  - [ ] Copy from build script specification
  - [ ] Create virtual environment: `python3.11 -m venv venv`
  - [ ] Activate: `source venv/bin/activate`
  - [ ] Install: `pip install -r requirements.txt`
  - [ ] Test GPU: `python -c "from cuml import GradientBoostingRegressor; print('GPU OK')"`

- [ ] **TASK 1.7**: Test integration
  - [ ] Start Redis: `redis-server --daemonize yes`
  - [ ] Start backend: `uvicorn src.main:app --reload`
  - [ ] Test health endpoint: `curl http://localhost:8000/health`
  - [ ] Verify WebSocket connection
  - [ ] Check Prometheus metrics at /metrics

**Deliverables Session 1:**
- ✅ FastAPI server running on port 8000
- ✅ Database initialized with schema
- ✅ All Python dependencies installed
- ✅ Optimizer and data fetcher integrated
- ✅ WebSocket and Prometheus working

**Validation Commands:**
```bash
# Should all return success
curl http://localhost:8000/health
curl http://localhost:8000/metrics
redis-cli ping
sqlite3 data/alchemist.db "SELECT name FROM sqlite_master WHERE type='table';"
```

---

### SESSION 2: CLI Tool & Service Management (Est. 1 hour)

**Goal:** Create user-friendly CLI for all operations

#### Checklist - CLI Development

- [ ] **TASK 2.1**: Create `backend/src/cli.py` - Main CLI tool
  - [ ] Import Typer, Rich, subprocess
  - [ ] Create app instance with Typer
  - [ ] Implement `/start` command (start Redis, backend, Prometheus)
  - [ ] Implement `/stop` command (graceful shutdown)
  - [ ] Implement `/status` command (health check all services)
  - [ ] Test: `python src/cli.py /start` starts services

- [ ] **TASK 2.2**: Add backtest commands
  - [ ] Implement `/backtest` command (trigger optimization)
  - [ ] Add progress tracking with Rich progress bars
  - [ ] Handle task ID and polling for results
  - [ ] Display results summary when complete
  - [ ] Test: `python src/cli.py /backtest 2022-01-01 2023-12-31`

- [ ] **TASK 2.3**: Add data management commands
  - [ ] Implement `/cache` command (warm data cache)
  - [ ] Add timerange and timeframe parameters
  - [ ] Show progress with spinner
  - [ ] Display cache statistics
  - [ ] Test: `python src/cli.py /cache --timerange 20220101-20231231`

- [ ] **TASK 2.4**: Add validation commands
  - [ ] Implement `/validate` command (run all validation scripts)
  - [ ] Run each validation script and collect results
  - [ ] Display pass/fail summary table
  - [ ] Exit with error code if any fail
  - [ ] Test: `python src/cli.py /validate`

- [ ] **TASK 2.5**: Add meta-parameter tuning
  - [ ] Implement `/tune-meta` command
  - [ ] Add parameter ranges as arguments
  - [ ] Show grid search progress
  - [ ] Save best config to meta.json
  - [ ] Test: `python src/cli.py /tune-meta`

- [ ] **TASK 2.6**: Add dry-run mode
  - [ ] Implement `/dry-run` command
  - [ ] Start paper trading mode
  - [ ] Show live P&L updates
  - [ ] Test: `python src/cli.py /dry-run --days 7`

- [ ] **TASK 2.7**: Add PID file management
  - [ ] Save process IDs to services.pids
  - [ ] Use PIDs for graceful shutdown
  - [ ] Handle missing PID file gracefully
  - [ ] Clean up PID file on shutdown

**Deliverables Session 2:**
- ✅ Full CLI with all commands working
- ✅ Service management (start/stop/status)
- ✅ Rich formatted output
- ✅ Progress tracking for long operations

**Validation Commands:**
```bash
# Should all work
python src/cli.py /start
python src/cli.py /status
python src/cli.py /cache --timerange 20220101-20220201 --timeframes 1d
python src/cli.py /validate
python src/cli.py /stop
```

---

### SESSION 3: Trading Strategy Implementation (Est. 1-2 hours)

**Goal:** Implement Freqtrade strategy with proper indicators and logic

#### Checklist - Strategy Development

- [ ] **TASK 3.1**: Create `backend/src/strategies/__init__.py` (empty file)

- [ ] **TASK 3.2**: Create `backend/src/strategies/hibernation_awakening.py`
  - [ ] Import Freqtrade IStrategy base class
  - [ ] Define strategy class HibernationAwakeningStrategy
  - [ ] Set timeframe = '1d', startup_candle_count = 200
  - [ ] Enable custom_stoploss, process_only_new_candles

- [ ] **TASK 3.3**: Implement populate_indicators()
  - [ ] Calculate ATR(20) for volatility
  - [ ] Calculate RSI(14) for momentum
  - [ ] Calculate volume SMA(20) and SMA(50)
  - [ ] Calculate VWAP(90) for fair value
  - [ ] Calculate ATR percentile (rolling 50)
  - [ ] Calculate price efficiency ratio
  - [ ] Calculate volume variance ratios
  - [ ] Calculate hodler ratio (long/short MA ratio)
  - [ ] Test: Indicators populate without errors

- [ ] **TASK 3.4**: Implement populate_entry_trend()
  - [ ] Condition 1: Low volatility (ATR percentile < 30%, efficiency < 30%)
  - [ ] Condition 2: Volume contraction (variance ratio < 25%)
  - [ ] Condition 3: Price value (below VWAP, hodler ratio check)
  - [ ] Create prefilter_pass signal
  - [ ] Entry: prefilter passed in last 30 days + volume spike + price momentum
  - [ ] Test: Entry signals generate on historical data

- [ ] **TASK 3.5**: Implement populate_exit_trend()
  - [ ] Set exit_long = 0 (use custom stop loss only)
  - [ ] Test: No exit signals generated

- [ ] **TASK 3.6**: Implement custom_entry_price()
  - [ ] Add slippage from config
  - [ ] Return proposed_rate * (1 + slippage)
  - [ ] Test: Slippage applied correctly

- [ ] **TASK 3.7**: Implement custom_exit_price()
  - [ ] Subtract slippage from config
  - [ ] Return proposed_rate * (1 - slippage)
  - [ ] Test: Slippage applied correctly

- [ ] **TASK 3.8**: Implement custom_stake_amount()
  - [ ] Get ATR from analyzed dataframe
  - [ ] Calculate risk-based position size
  - [ ] Use risk_per_trade parameter from config
  - [ ] Respect min_stake and max_stake limits
  - [ ] Test: Position sizes scale with volatility

- [ ] **TASK 3.9**: Implement custom_stoploss()
  - [ ] Get current candle from dataframe
  - [ ] Calculate ATR-based stop distance
  - [ ] Implement time-based exit (time_expiry_days)
  - [ ] Return -0.01 to trigger stop, 1.0 to continue
  - [ ] Test: Stops trigger at correct levels

- [ ] **TASK 3.10**: Test strategy with Freqtrade
  - [ ] Create minimal freqtrade config
  - [ ] Run backtest: `freqtrade backtesting --strategy HibernationAwakeningStrategy`
  - [ ] Verify trades are generated
  - [ ] Check RAPF calculation
  - [ ] Validate no lookahead bias

**Deliverables Session 3:**
- ✅ Complete Freqtrade strategy
- ✅ All indicators implemented
- ✅ Entry/exit logic working
- ✅ Custom risk management
- ✅ Backtests run successfully

**Validation Commands:**
```bash
# Should generate trades
freqtrade backtesting \
  --strategy HibernationAwakeningStrategy \
  --config config/strategy.json \
  --datadir data/binance \
  --timerange 20220101-20220201 \
  --pairs BTC/USDT ETH/USDT
```

---

### SESSION 4: Helper Utilities (Est. 1-2 hours)

**Goal:** Create all supporting utility scripts

#### Checklist - Utility Scripts

- [ ] **TASK 4.1**: Create `backend/src/utils/__init__.py` (empty file)

- [ ] **TASK 4.2**: Create `backend/src/utils/universe_builder.py`
  - [ ] Import ccxt for Binance API
  - [ ] Function: build_universe(date, liquidity_threshold)
  - [ ] Load markets from Binance
  - [ ] Filter: active pairs ending with /USDT
  - [ ] Filter: minimum 90 days trading history
  - [ ] Filter: minimum USD volume (30-day average)
  - [ ] Filter: minimum volatility (20% range)
  - [ ] Add 50ms sleep for rate limiting
  - [ ] Return list of qualified pairs
  - [ ] Test: Returns ~100-150 coins

- [ ] **TASK 4.3**: Create `backend/src/scripts/__init__.py` (empty file)

- [ ] **TASK 4.4**: Create `backend/src/scripts/validate_determinism.py`
  - [ ] Run same backtest 3 times with fixed seed
  - [ ] Compare RAPF scores
  - [ ] Fail if variance > 0.001
  - [ ] Print success/failure message
  - [ ] Exit with code 0 (success) or 1 (failure)
  - [ ] Test: Script passes with deterministic config

- [ ] **TASK 4.5**: Create `backend/src/scripts/validate_lookahead.py`
  - [ ] Parse strategy file with AST
  - [ ] Walk AST looking for .shift() calls
  - [ ] Check if shift argument is negative
  - [ ] Fail if negative shift found (lookahead bias)
  - [ ] Print success/failure message
  - [ ] Test: Script passes on hibernation_awakening.py

- [ ] **TASK 4.6**: Create `backend/src/scripts/validate_data.py`
  - [ ] Connect to database
  - [ ] Count rows in ohlcv table
  - [ ] Fail if count < 1000
  - [ ] Check for NULL values
  - [ ] Check for duplicate timestamps
  - [ ] Print data quality report
  - [ ] Test: Script passes after cache warming

- [ ] **TASK 4.7**: Create `backend/src/scripts/validate_circuit_breakers.py`
  - [ ] Load config/strategy.json
  - [ ] Check: risk_per_trade <= 0.02
  - [ ] Check: atr_stop_mult >= 1.0
  - [ ] Check: vol_contract_pctile <= 0.5
  - [ ] Fail if any violated
  - [ ] Print violations
  - [ ] Test: Script passes with safe defaults

- [ ] **TASK 4.8**: Create `backend/src/scripts/validate_meta_bounds.py`
  - [ ] Load config/meta.json
  - [ ] Get META_PARAM_BOUNDS from optimizer.py
  - [ ] Check each meta parameter is in bounds
  - [ ] Fail if any out of bounds
  - [ ] Print violations
  - [ ] Test: Script passes with default meta config

**Deliverables Session 4:**
- ✅ Universe builder working
- ✅ All 5 validation scripts implemented
- ✅ Validation suite passes
- ✅ Data quality checks in place

**Validation Commands:**
```bash
# Should all pass
python src/scripts/validate_determinism.py
python src/scripts/validate_lookahead.py
python src/scripts/validate_data.py
python src/scripts/validate_circuit_breakers.py
python src/scripts/validate_meta_bounds.py
```

---

### SESSION 5: Frontend Dashboard (Est. 2-3 hours)

**Goal:** Create React web UI with real-time updates

#### Checklist - Frontend Setup

- [ ] **TASK 5.1**: Create `frontend/package.json`
  - [ ] Set name: "alchemist-lab", version: "3.0.0"
  - [ ] Add scripts: dev, build, preview
  - [ ] Add dependencies: react, react-dom, recharts, axios, tailwindcss
  - [ ] Add devDependencies: vite, @vitejs/plugin-react
  - [ ] Test: `npm install` works without errors

- [ ] **TASK 5.2**: Create `frontend/vite.config.js`
  - [ ] Import vite and react plugin
  - [ ] Configure server port 3000
  - [ ] Enable CORS for backend (port 8000)
  - [ ] Test: `npm run dev` starts dev server

- [ ] **TASK 5.3**: Create `frontend/index.html`
  - [ ] Add meta tags (charset, viewport)
  - [ ] Set title: "Alchemist Lab v3.0.1"
  - [ ] Create root div
  - [ ] Import main.jsx as module
  - [ ] Test: HTML validates

- [ ] **TASK 5.4**: Create `frontend/src/main.jsx`
  - [ ] Import React, ReactDOM, App component
  - [ ] Import styles (design-system.css, tailwind.css)
  - [ ] Render App in StrictMode
  - [ ] Mount to root element
  - [ ] Test: App renders without errors

- [ ] **TASK 5.5**: Create `frontend/src/App.jsx`
  - [ ] Import Dashboard component
  - [ ] Create simple app container
  - [ ] Render Dashboard
  - [ ] Test: Dashboard mounts

#### Checklist - Dashboard Page

- [ ] **TASK 5.6**: Create `frontend/src/pages/Dashboard.jsx`
  - [ ] Import all child components
  - [ ] Set up state: config, results, gpuAvailable
  - [ ] Fetch GPU status from /health on mount
  - [ ] Create runBacktest function (POST /api/backtest)
  - [ ] Poll for results until complete
  - [ ] Render header with title and GPU status
  - [ ] Render grid layout with all components
  - [ ] Test: Dashboard renders with all sections

#### Checklist - UI Components

- [ ] **TASK 5.7**: Create `frontend/src/components/ConfigurationPanel.jsx`
  - [ ] Accept config and onChange props
  - [ ] Create range sliders for: liquidity_threshold, training_window, ema_smoothing_tau, workers
  - [ ] Create checkbox for gpu_acceleration
  - [ ] Create "Start Dry-Run" button (POST /api/dry-run)
  - [ ] Create "Tune Meta-Parameters" button
  - [ ] Test: Sliders update config state

- [ ] **TASK 5.8**: Create `frontend/src/components/ProgressLogs.jsx`
  - [ ] Set up WebSocket connection to ws://localhost:8000/ws/logs
  - [ ] Listen for messages and append to logs array
  - [ ] Show connection status indicator
  - [ ] Auto-scroll to latest log
  - [ ] Limit to last 100 logs
  - [ ] Test: Receives and displays logs in real-time

- [ ] **TASK 5.9**: Create `frontend/src/components/GPUMonitor.jsx`
  - [ ] Accept available and showDetails props
  - [ ] Show GPU status indicator (green/red)
  - [ ] If showDetails, poll /gpu-stats for utilization
  - [ ] Display utilization percentage
  - [ ] Test: Shows GPU availability correctly

- [ ] **TASK 5.10**: Create `frontend/src/components/MetricsSummary.jsx`
  - [ ] Accept results prop
  - [ ] Create grid of metric cards
  - [ ] Display: Sharpe ratio, Sortino ratio, MC drawdown, RAPF, param robustness, regime robustness
  - [ ] Color code by value (green/yellow/red)
  - [ ] Test: Displays all metrics when results available

- [ ] **TASK 5.11**: Create `frontend/src/components/ResultsSummary.jsx`
  - [ ] Accept results prop
  - [ ] Display: total trades, data points, final RAPF, convergence iterations, GPU status
  - [ ] Format numbers with commas and decimals
  - [ ] Test: Shows summary correctly

- [ ] **TASK 5.12**: Create `frontend/src/components/RegimeAnalysis.jsx`
  - [ ] Accept results prop
  - [ ] Display cards for: bull, bear, sideways regime scores
  - [ ] Show overall robustness percentage
  - [ ] Color code by regime performance
  - [ ] Test: Displays regime breakdown

- [ ] **TASK 5.13**: Create `frontend/src/components/EquityCurveChart.jsx`
  - [ ] Import Recharts (LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip)
  - [ ] Accept results prop
  - [ ] Generate equity curve from RAPF
  - [ ] Plot with responsive container
  - [ ] Test: Chart renders with mock data

- [ ] **TASK 5.14**: Create `frontend/src/components/TradeListTable.jsx`
  - [ ] Accept results prop
  - [ ] Generate sample trades (coin, profit%, size, duration)
  - [ ] Create table with scrollable body
  - [ ] Color code profit (green/red)
  - [ ] Test: Table displays 100 rows

#### Checklist - Styling

- [ ] **TASK 5.15**: Create `frontend/src/styles/design-system.css`
  - [ ] Import Google Fonts (Inter, JetBrains Mono, Orbitron)
  - [ ] Define CSS variables (colors, fonts, shadows)
  - [ ] Create utility classes: glass-card, neon-button, data-text, header-text, log-stream
  - [ ] Add status indicators: status-running, status-stopped
  - [ ] Add pulse animation
  - [ ] Test: Styles apply correctly

- [ ] **TASK 5.16**: Create `frontend/src/styles/tailwind.css`
  - [ ] Import tailwind base, components, utilities
  - [ ] Test: Tailwind classes work

**Deliverables Session 5:**
- ✅ React app running on port 3000
- ✅ Dashboard with all components
- ✅ Real-time WebSocket logs
- ✅ Charts and visualizations
- ✅ Responsive design

**Validation Commands:**
```bash
cd frontend
npm install
npm run dev
# Open http://localhost:3000
# Should see dashboard with all sections
```

---

### SESSION 6: Docker Deployment (Est. 1-2 hours)

**Goal:** Containerize entire application with GPU support

#### Checklist - Docker Configuration

- [ ] **TASK 6.1**: Create `backend/Dockerfile`
  - [ ] FROM nvidia/cuda:12.2.0-devel-ubuntu22.04
  - [ ] Install system dependencies (python3.11, wkhtmltopdf, redis)
  - [ ] Set WORKDIR /app
  - [ ] Copy requirements.txt and install
  - [ ] Copy source code
  - [ ] Run init_db.py
  - [ ] Test GPU: python -c "import cupy; print(cupy.cuda.get_device_name())"
  - [ ] EXPOSE 8000
  - [ ] Create non-root user 'alchemist'
  - [ ] CMD to start uvicorn
  - [ ] Test: `docker build -t alchemist-backend .` succeeds

- [ ] **TASK 6.2**: Create `frontend/Dockerfile`
  - [ ] FROM node:18-slim
  - [ ] Set WORKDIR /app
  - [ ] Copy package.json and package-lock.json
  - [ ] Run npm ci --only=production
  - [ ] Copy source code
  - [ ] Run npm run build
  - [ ] EXPOSE 3000
  - [ ] CMD to run preview server
  - [ ] Test: `docker build -t alchemist-frontend .` succeeds

- [ ] **TASK 6.3**: Create `docker-compose.yml`
  - [ ] Version: '3.8'
  - [ ] Define services: redis, prometheus, backend, frontend
  - [ ] Redis: image redis:7-alpine, port 6379
  - [ ] Prometheus: image prom/prometheus, port 9090, volume for config
  - [ ] Backend: build ./backend, port 8000, depends_on redis, GPU resources
  - [ ] Frontend: build ./frontend, port 3000, depends_on backend
  - [ ] Add volume mounts for data persistence
  - [ ] Configure GPU passthrough for backend (nvidia driver, count: 1)
  - [ ] Test: `docker-compose up --build` starts all services

- [ ] **TASK 6.4**: Create `.dockerignore` files
  - [ ] Backend: ignore venv/, __pycache__/, *.pyc, .env, data/
  - [ ] Frontend: ignore node_modules/, dist/, .env
  - [ ] Test: Build time reduced

- [ ] **TASK 6.5**: Test complete Docker stack
  - [ ] Start: `docker-compose up -d`
  - [ ] Check logs: `docker-compose logs -f backend`
  - [ ] Verify GPU: `docker exec backend nvidia-smi`
  - [ ] Test health: `curl http://localhost:8000/health`
  - [ ] Test frontend: Open http://localhost:3000
  - [ ] Stop: `docker-compose down`

**Deliverables Session 6:**
- ✅ Backend Dockerfile with GPU support
- ✅ Frontend Dockerfile
- ✅ docker-compose.yml orchestration
- ✅ All services start and communicate
- ✅ GPU passthrough working

**Validation Commands:**
```bash
# Should all work
docker-compose up -d
docker-compose ps  # All services running
curl http://localhost:8000/health
curl http://localhost:3000
docker exec backend nvidia-smi  # Shows GPU
docker-compose down
```

---

### SESSION 7: Integration & End-to-End Testing (Est. 1-2 hours)

**Goal:** Test complete workflow from data fetch to results display

#### Checklist - End-to-End Workflow

- [ ] **TASK 7.1**: Complete data pipeline test
  - [ ] Start all services (docker-compose or local)
  - [ ] Run: `python src/cli.py /cache --timerange 20220101-20220201 --timeframes 1d`
  - [ ] Verify: Database populated with ~100 coins × 1 month data
  - [ ] Check: No rate limit errors
  - [ ] Verify: Fetch completed in <60 seconds

- [ ] **TASK 7.2**: Complete optimization pipeline test
  - [ ] Run: `python src/cli.py /backtest 2022-01-01 2022-02-01`
  - [ ] Verify: Surrogate model loads or trains
  - [ ] Verify: CMA-ES runs with proper parallelization
  - [ ] Verify: All workers busy (check CPU usage)
  - [ ] Verify: Optimization converges in <30 iterations
  - [ ] Check: Results saved to database
  - [ ] Check: PDF report generated

- [ ] **TASK 7.3**: Frontend integration test
  - [ ] Open dashboard at http://localhost:3000
  - [ ] Verify: GPU status shows correctly
  - [ ] Click: "Run Backtest" button
  - [ ] Verify: WebSocket logs appear in real-time
  - [ ] Verify: Progress updates shown
  - [ ] Verify: Results populate all sections when complete
  - [ ] Check: Charts render correctly
  - [ ] Check: Metrics show in summary cards

- [ ] **TASK 7.4**: Validation suite test
  - [ ] Run: `python src/cli.py /validate`
  - [ ] Verify: All 5 validation scripts pass
  - [ ] Check: Determinism test passes
  - [ ] Check: Lookahead bias test passes
  - [ ] Check: Data integrity test passes
  - [ ] Check: Circuit breakers test passes
  - [ ] Check: Meta bounds test passes

- [ ] **TASK 7.5**: Performance benchmarking
  - [ ] Run full backtest with 100 coins, 90 days
  - [ ] Measure: Cache warming time
  - [ ] Measure: Surrogate training time
  - [ ] Measure: CMA-ES optimization time
  - [ ] Measure: Robustness testing time
  - [ ] Total time should be <60 minutes
  - [ ] Compare to targets in spec

- [ ] **TASK 7.6**: Error handling test
  - [ ] Test: Stop Redis mid-backtest (should handle gracefully)
  - [ ] Test: Invalid API key (should show error)
  - [ ] Test: GPU OOM (should fall back to CPU)
  - [ ] Test: Binance 429 error (should retry with backoff)
  - [ ] Test: Network timeout (should retry)
  - [ ] All errors should be logged clearly

- [ ] **TASK 7.7**: Security & safety test
  - [ ] Verify: .env file not committed to git
  - [ ] Verify: API keys not in logs
  - [ ] Verify: Audit log created for parameter changes
  - [ ] Verify: Circuit breakers prevent excessive risk
  - [ ] Verify: Rate limiter prevents IP ban

**Deliverables Session 7:**
- ✅ Complete workflow tested end-to-end
- ✅ All components integrated
- ✅ Performance meets targets
- ✅ Error handling robust
- ✅ Security measures in place

**Validation Commands:**
```bash
# Complete workflow
docker-compose up -d
python src/cli.py /cache --timerange 20220101-20220201 --timeframes 1d
python src/cli.py /backtest 2022-01-01 2022-02-01
python src/cli.py /validate
# Open http://localhost:3000 and verify dashboard
docker-compose down
```

---

## 📋 Detailed File Specifications

### Critical Files (Build These First)

#### 1. `backend/src/main.py` - FastAPI Server

**Purpose:** REST API server with WebSocket support

**Dependencies:**
```python
from fastapi import FastAPI, BackgroundTasks, HTTPException, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json, os, sqlite3, redis, subprocess, sys
from datetime import datetime
from prometheus_client import Counter, Histogram, Gauge, generate_latest
from celery import Celery
```

**Key Components:**
```python
app = FastAPI(title="Alchemist Lab v3.0.1")
celery_app = Celery("tasks", broker="redis://localhost:6379/0")
redis_client = redis.Redis(host='localhost', port=6379, db=0)

# Pydantic models
class BacktestRequest(BaseModel):
    start_date: str
    end_date: str
    liquidity_threshold: float = 1_000_000
    training_window: int = 90
    optimize: bool = True
    workers: int = 10
    gpu_acceleration: bool = False

class DryRunRequest(BaseModel):
    days: int = 7
    gpu: bool = False

# Endpoints
@app.post("/api/backtest")           # Start backtest
@app.get("/api/backtest/{task_id}")  # Get status
@app.post("/api/dry-run")            # Start dry-run
@app.get("/api/regime-scores/{task_id}")  # Get regime analysis
@app.get("/api/metrics")             # Prometheus metrics
@app.get("/health")                  # Health check
@app.websocket("/ws/logs")           # Real-time logs

# Celery tasks
@celery_app.task
def run_backtest(task_id: str, config: dict):
    # Import optimizer
    # Run optimization
    # Generate PDF report
    # Save results to database
```

**Estimated Lines:** ~250 lines

**Testing:**
```bash
uvicorn src.main:app --reload
curl http://localhost:8000/docs  # Should show Swagger UI
```

---

#### 2. `backend/src/cli.py` - CLI Tool

**Purpose:** User-friendly command-line interface

**Dependencies:**
```python
import typer
import subprocess, os, time, uuid, requests
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
```

**Key Components:**
```python
app = typer.Typer(help="Alchemist Trading Lab CLI v3.0.1")
console = Console()

@app.command("/start")   # Start all services
@app.command("/stop")    # Stop all services
@app.command("/status")  # Service health check
@app.command("/backtest")  # Run backtest
@app.command("/cache")   # Warm data cache
@app.command("/validate")  # Run validation suite
@app.command("/tune-meta")  # Optimize meta-parameters
@app.command("/dry-run")  # Start paper trading

# Each command uses Rich for formatted output
# PID management for service tracking
# Progress bars for long operations
```

**Estimated Lines:** ~200 lines

**Testing:**
```bash
python src/cli.py /start
python src/cli.py /status
python src/cli.py /stop
```

---

#### 3. `backend/src/strategies/hibernation_awakening.py` - Trading Strategy

**Purpose:** Freqtrade strategy implementation

**Dependencies:**
```python
import numpy as np, pandas as pd, talib.abstract as ta, os, warnings
from freqtrade.strategy.interface import IStrategy
```

**Key Components:**
```python
class HibernationAwakeningStrategy(IStrategy):
    timeframe = '1d'
    startup_candle_count = 200
    use_custom_stoploss = True
    process_only_new_candles = True

    def populate_indicators(self, dataframe, metadata):
        # Calculate all indicators

    def populate_entry_trend(self, dataframe, metadata):
        # Define entry conditions

    def populate_exit_trend(self, dataframe, metadata):
        # Define exit conditions

    def custom_stake_amount(self, pair, current_time, current_rate, ...):
        # Risk-based position sizing

    def custom_stoploss(self, pair, trade, current_time, current_rate, ...):
        # ATR-based stop loss
```

**Estimated Lines:** ~150 lines

**Testing:**
```bash
freqtrade backtesting --strategy HibernationAwakeningStrategy \
  --config config/strategy.json --timerange 20220101-20220131
```

---

#### 4. `backend/src/utils/universe_builder.py` - Coin Filtering

**Purpose:** Filter liquid, tradable coins from Binance

**Dependencies:**
```python
import ccxt, time, sys
from datetime import datetime, timedelta
```

**Key Components:**
```python
def build_universe(date: datetime, liquidity_threshold: float) -> List[str]:
    exchange = ccxt.binance({'enableRateLimit': True})
    markets = exchange.load_markets()

    filtered = []
    for pair in all_pairs:
        # Filter by: active, USDT pairs, 90+ days history
        # Filter by: volume > threshold
        # Filter by: volatility > 20%
        # Sleep 50ms for rate limiting
        filtered.append(pair)

    return filtered
```

**Estimated Lines:** ~40 lines

**Testing:**
```python
from utils.universe_builder import build_universe
coins = build_universe(datetime.now(), 1_000_000)
print(f"Found {len(coins)} coins")  # Should be ~100-150
```

---

#### 5. `frontend/src/pages/Dashboard.jsx` - Main UI

**Purpose:** Central dashboard with all components

**Dependencies:**
```jsx
import React, { useState, useEffect } from 'react';
import ConfigurationPanel from '../components/ConfigurationPanel';
import ProgressLogs from '../components/ProgressLogs';
// ... other components
```

**Key Components:**
```jsx
const Dashboard = () => {
  const [config, setConfig] = useState({...});
  const [results, setResults] = useState(null);
  const [gpuAvailable, setGpuAvailable] = useState(false);

  useEffect(() => {
    // Fetch GPU status on mount
  }, []);

  const runBacktest = async () => {
    // POST to /api/backtest
    // Poll for results
    // Update state when complete
  };

  return (
    <div className="app-container">
      <header>...</header>
      <div className="dashboard-grid">
        {/* All components */}
      </div>
    </div>
  );
};
```

**Estimated Lines:** ~80 lines

**Testing:**
```bash
npm run dev
# Open http://localhost:3000
# Should see full dashboard
```

---

### Supporting Files (Build After Critical Files)

#### Validation Scripts (5 files, ~50 lines each)

**Common Pattern:**
```python
import sys
# Import dependencies
# Run test
# Print result
# sys.exit(0 if pass else 1)
```

1. `validate_determinism.py` - Run backtest 3x, compare results
2. `validate_lookahead.py` - AST parse for negative .shift()
3. `validate_data.py` - Check database row count and integrity
4. `validate_circuit_breakers.py` - Validate risk parameters
5. `validate_meta_bounds.py` - Validate meta-parameters in bounds

---

#### UI Components (8 files, ~30-100 lines each)

**Common Pattern:**
```jsx
import React from 'react';
export default ({ prop1, prop2 }) => (
  <div className="glass-card">
    {/* Component JSX */}
  </div>
);
```

1. `ConfigurationPanel.jsx` - Sliders and checkboxes for config
2. `ProgressLogs.jsx` - WebSocket log stream
3. `GPUMonitor.jsx` - GPU status indicator
4. `MetricsSummary.jsx` - Grid of metric cards
5. `ResultsSummary.jsx` - Text summary
6. `RegimeAnalysis.jsx` - Bull/bear/sideways scores
7. `EquityCurveChart.jsx` - Recharts line chart
8. `TradeListTable.jsx` - Scrollable trade history

---

## 🔌 API Specifications

### REST Endpoints

#### POST /api/backtest
**Request:**
```json
{
  "start_date": "2022-01-01",
  "end_date": "2023-12-31",
  "liquidity_threshold": 1000000,
  "training_window": 90,
  "optimize": true,
  "workers": 10,
  "gpu_acceleration": true
}
```

**Response:**
```json
{
  "task_id": "backtest_20250109_143022",
  "status": "queued"
}
```

#### GET /api/backtest/{task_id}
**Response:**
```json
{
  "status": "completed",
  "results": {
    "final_rapf": 4.523,
    "out_of_sample_rapf": 3.782,
    "sharpe_ratio": 2.15,
    "sortino_ratio": 3.42,
    "monte_carlo_var_95": 18.73,
    "parameter_robustness_score": 0.873,
    "regime_scores": {
      "bull": 4.235,
      "bear": 2.891,
      "sideways": 3.512,
      "overall_robustness": 0.684
    },
    "total_trades_simulated": 12847,
    "convergence_iterations": 34,
    "gpu_acceleration": true
  }
}
```

#### WebSocket /ws/logs
**Message Format:**
```json
{
  "type": "log",
  "message": "[14:30:22] 🚀 Optimizer v3.0.1 initialized"
}
```

---

## 🗄️ Database Schema

### SQLite Tables

```sql
-- Backtest tracking
CREATE TABLE backtests (
  id TEXT PRIMARY KEY,
  created_at TEXT,
  config TEXT,
  status TEXT,
  results TEXT
);

-- Parameter history
CREATE TABLE parameters_history (
  id INTEGER PRIMARY KEY,
  backtest_id TEXT,
  date TEXT,
  parameters TEXT,
  fitness REAL
);

-- OHLCV data
CREATE TABLE ohlcv (
  timestamp INTEGER,
  open REAL,
  high REAL,
  low REAL,
  close REAL,
  volume REAL,
  coin TEXT,
  timeframe TEXT,
  date TEXT
);
CREATE INDEX idx_coin_timeframe_date ON ohlcv(coin, timeframe, date);

-- Dry run tracking
CREATE TABLE dry_runs (
  id TEXT PRIMARY KEY,
  started_at TEXT,
  status TEXT,
  current_profit REAL,
  max_drawdown REAL
);
```

---

## 🔧 Configuration Files

### meta.json
```json
{
  "training_window": 90,
  "ema_smoothing_tau": 10,
  "max_iterations_initial": 50,
  "max_iterations_adaptive": 15,
  "retrain_frequency_days": 3,
  "convergence_sensitivity": 0.005,
  "popsize": 10,
  "walk_forward_test_days": 30,
  "walk_forward_train_days": 90
}
```

### strategy.json
```json
{
  "atr_stop_mult": 2.5,
  "risk_per_trade": 0.005,
  "dyn_stop_base": 1.5,
  "rsi_exit_period": 7,
  "vol_spike_threshold": 2.0,
  "vol_contract_pctile": 0.30,
  "vol_variance_limit": 0.25,
  "correlation_cap": 0.7,
  "time_expiry_days": 10,
  "fear_greed_mult": 1.5,
  "fee": 0.001,
  "slippage": 0.0005
}
```

### .env
```bash
ALCHEMIST_API_KEY=your-secure-api-key-here
BINANCE_API_KEY=your-binance-api-key
BINANCE_API_SECRET=your-binance-secret
REDIS_URL=redis://localhost:6379/0
DATABASE_URL=sqlite:///data/alchemist.db
```

---

## 🧪 Testing Strategy

### Unit Tests (Not Implemented Yet)
```python
# tests/test_optimizer.py
def test_parameter_bounds():
    # Test parameters stay within bounds

def test_surrogate_accuracy():
    # Test surrogate predictions vs actual

def test_early_stopping():
    # Test convergence detection
```

### Integration Tests
```python
# tests/test_integration.py
def test_full_workflow():
    # Cache → Optimize → Report

def test_api_endpoints():
    # Test all REST endpoints

def test_websocket():
    # Test real-time logs
```

### Performance Tests
```python
# tests/test_performance.py
def test_optimization_speed():
    # Should complete in <60 min

def test_data_fetch_speed():
    # Should fetch 100 coins in <60 sec

def test_parallelization():
    # All workers should be busy
```

---

## 📦 Deployment Options

### Option 1: Local Development

**Prerequisites:**
- Python 3.11+
- Node.js 18+
- Redis 6.0+
- CUDA 12.x + cuDNN 8.x (for GPU)

**Setup:**
```bash
# Backend
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python src/utils/init_db.py

# Frontend
cd frontend
npm install

# Start services
redis-server --daemonize yes
cd backend && python src/cli.py /start
```

---

### Option 2: Docker Deployment

**Prerequisites:**
- Docker 19.03+
- docker-compose 2.0+
- nvidia-docker2 (for GPU)

**Setup:**
```bash
# Build and start
docker-compose up --build -d

# View logs
docker-compose logs -f backend

# Access
# Dashboard: http://localhost:3000
# API: http://localhost:8000/docs
# Metrics: http://localhost:9090

# Stop
docker-compose down
```

---

### Option 3: Cloud Deployment (AWS/GCP)

**GPU Instance Types:**
- AWS: g4dn.xlarge (NVIDIA T4, $0.526/hr)
- AWS: p3.2xlarge (NVIDIA V100, $3.06/hr)
- GCP: n1-standard-4 + NVIDIA T4 ($0.35/hr GPU)

**Setup:**
```bash
# Launch GPU instance with Ubuntu 20.04
# Install nvidia-docker2
# Clone repository
# docker-compose up -d
```

---

## 🚨 Known Issues & Solutions

### Issue 1: cuML Installation Fails

**Symptom:**
```
ERROR: Could not find a version that satisfies cuml-cu12
```

**Solution:**
```bash
# Install matching CUDA version first
# Check: nvidia-smi (shows CUDA version)
# Install: pip install cuml-cu12x (replace x with your CUDA minor version)
# Or use CPU-only: pip install scikit-learn
```

---

### Issue 2: Binance Rate Limit (429)

**Symptom:**
```
⚠️  Rate limit (429) for BTC/USDT 1d, waiting 2s
```

**Solution:**
- Normal behavior! Fetcher retries automatically
- If frequent, reduce rate: `rate_limit_ms=200` (5 req/sec)
- Check response headers for used weight

---

### Issue 3: GPU Out of Memory

**Symptom:**
```
RuntimeError: CUDA out of memory
```

**Solution:**
```python
# Reduce surrogate model size
n_estimators=100,  # Instead of 200
max_depth=3,       # Instead of 5

# Reduce worker count
workers=4,  # Instead of 10
```

---

### Issue 4: Docker GPU Not Accessible

**Symptom:**
```
docker: Error response from daemon: could not select device driver "nvidia"
```

**Solution:**
```bash
# Install nvidia-docker2
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -s -L https://nvidia.github.io/nvidia-docker/gpgkey | sudo apt-key add -
curl -s -L https://nvidia.github.io/nvidia-docker/$distribution/nvidia-docker.list | sudo tee /etc/apt/sources.list.d/nvidia-docker.list
sudo apt-get update && sudo apt-get install -y nvidia-docker2
sudo systemctl restart docker

# Test
docker run --rm --gpus all nvidia/cuda:12.2.0-base nvidia-smi
```

---

## 🎯 Success Criteria

### Phase Completion Checklist

**Backend Complete:**
- [ ] All REST endpoints respond correctly
- [ ] WebSocket streams logs in real-time
- [ ] Database schema created and queryable
- [ ] Celery tasks execute successfully
- [ ] Prometheus metrics exposed at /metrics

**CLI Complete:**
- [ ] All 8 commands work (/start, /stop, /status, /backtest, /cache, /validate, /tune-meta, /dry-run)
- [ ] Rich formatting displays correctly
- [ ] Progress bars update smoothly
- [ ] PID management works (start/stop cycles)

**Strategy Complete:**
- [ ] Freqtrade backtests run without errors
- [ ] Trades are generated on historical data
- [ ] All indicators populate correctly
- [ ] Custom stop loss triggers appropriately
- [ ] Risk-based position sizing works

**Frontend Complete:**
- [ ] Dashboard renders all components
- [ ] WebSocket connection established
- [ ] Charts display data correctly
- [ ] Configuration changes update state
- [ ] Run Backtest button triggers API call

**Docker Complete:**
- [ ] All services start with docker-compose up
- [ ] GPU accessible from backend container
- [ ] Services communicate correctly
- [ ] Data persists across restarts
- [ ] Logs accessible via docker-compose logs

**Integration Complete:**
- [ ] Full workflow: cache → optimize → results → display
- [ ] All validation scripts pass
- [ ] Performance targets met (<60 min backtest)
- [ ] Error handling works (Redis down, API errors, etc.)
- [ ] Security measures in place (no secrets in logs, audit trail)

---

## 📚 Reference Materials

### Existing Files

1. **optimizer_v3.0.1.py** - Core optimizer (583 lines)
   - Fixed parallelization
   - cuML GPU acceleration
   - Walk-forward validation
   - Audit logging

2. **safe_data_fetcher.py** - Async data fetcher (385 lines)
   - 8 req/sec safe rate
   - Exponential backoff
   - IP ban protection
   - Progress tracking

3. **README_v3.0.1.md** - User documentation (850 lines)
   - Installation guide
   - Usage examples
   - Troubleshooting
   - FAQ

4. **build_v3.0.1_optimized.sh** - Partial build script (139 lines)
   - Requirements specification
   - Configuration templates
   - Environment setup

### External References

- **CMA-ES**: Hansen's Evolution Strategy paper
- **Freqtrade**: https://www.freqtrade.io/en/stable/
- **cuML**: https://docs.rapids.ai/api/cuml/stable/
- **Binance API**: https://developers.binance.com/docs/
- **FastAPI**: https://fastapi.tiangolo.com/
- **React**: https://react.dev/

---

## 🔮 Future Enhancements

### Phase 8: Live Trading (Not Implemented)
- [ ] Exchange connection management
- [ ] Order execution with retry logic
- [ ] Position tracking and reconciliation
- [ ] Risk monitoring and circuit breakers
- [ ] Emergency stop mechanisms

### Phase 9: Advanced Features (Not Implemented)
- [ ] Multiple strategy support
- [ ] Portfolio optimization across strategies
- [ ] Advanced risk metrics (VaR, CVaR, Kelly criterion)
- [ ] Machine learning model upgrades (LSTM, Transformers)
- [ ] Automated hyperparameter tuning (Optuna, Ray Tune)

### Phase 10: Scaling (Not Implemented)
- [ ] Kubernetes deployment
- [ ] Multi-GPU support
- [ ] Distributed backtesting
- [ ] Cloud-native architecture
- [ ] Auto-scaling based on load

---

## 📞 Support & Maintenance

### Getting Help

1. Check README_v3.0.1.md for common issues
2. Review CLAUDE.md (this file) for implementation details
3. Check logs: `docker-compose logs -f backend`
4. Verify services: `python src/cli.py /status`

### Maintenance Tasks

**Daily:**
- Monitor backtest results
- Check error logs
- Verify data cache is up-to-date

**Weekly:**
- Reoptimize parameters (every 3 days recommended)
- Review regime scores
- Update surrogate model

**Monthly:**
- Review and update meta-parameters
- Analyze strategy performance vs market
- Update dependencies (pip, npm)

---

## ✅ Final Checklist - Ready for Production

- [ ] All 49 files created and tested
- [ ] All 7 implementation sessions completed
- [ ] End-to-end workflow tested
- [ ] Performance targets met
- [ ] Docker deployment working
- [ ] Documentation complete
- [ ] Security measures in place
- [ ] Error handling robust
- [ ] Monitoring and logging active
- [ ] Backup and recovery tested

---

**Last Updated:** 2025-01-09
**Version:** 3.0.1
**Status:** Implementation Guide Complete

**Ready to build? Start with Session 1!** 🚀
