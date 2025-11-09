# 🚀 Alchemist Trading Lab v3.0.1 - Quick Start Guide

## Prerequisites

Before starting, make sure you have:

1. **Python 3.11+** installed
2. **Node.js 18+** installed
3. **Redis** running (see below for installation options)

## Redis Installation Options

### Option 1: Windows Native
Download from: https://github.com/microsoftarchive/redis/releases
- Download the `.msi` installer
- Run and install
- Redis will start automatically as a Windows service

### Option 2: Docker (Recommended)
```bash
docker run -d -p 6379:6379 --name redis redis:7-alpine
```

### Option 3: WSL
```bash
sudo apt-get update
sudo apt-get install redis-server
redis-server --daemonize yes
```

## Quick Start

### Using Claude Code Slash Commands (Easiest)

1. **Start all services:**
   ```
   /start
   ```
   This will:
   - Check Redis connection
   - Start the FastAPI backend on port 8000
   - Start the React frontend on port 3000
   - Open your browser to http://localhost:3000

2. **Use the Web UI:**
   - Configure your backtest parameters
   - Click "Run Backtest"
   - Watch real-time progress in the logs
   - View results when complete

3. **Stop all services:**
   ```
   /stop
   ```

### Manual Setup (Alternative)

If you prefer to start services manually:

1. **Backend:**
   ```bash
   cd backend
   # First time only:
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt

   # Start server:
   uvicorn src.main:app --reload
   ```

2. **Frontend:**
   ```bash
   cd frontend
   # First time only:
   npm install

   # Start dev server:
   npm run dev
   ```

3. **Open browser:**
   Navigate to http://localhost:3000

## API Documentation

Once the backend is running, visit:
- **Interactive API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health
- **Metrics:** http://localhost:8000/api/metrics

## File Structure

```
trading_with_K2/
├── backend/
│   ├── src/
│   │   ├── main.py              # FastAPI server
│   │   ├── optimizer.py         # CMA-ES optimizer
│   │   ├── strategies/          # Trading strategies
│   │   └── utils/               # Helper utilities
│   ├── config/                  # Configuration files
│   └── data/                    # Database and cached data
├── frontend/
│   └── src/
│       ├── pages/               # React pages
│       ├── components/          # UI components
│       └── styles/              # CSS styling
└── .claude/
    └── commands/                # Slash commands
```

## Troubleshooting

### Port Already in Use
If you get "port already in use" errors:
```bash
# Find process on port 3000 or 8000
netstat -ano | findstr :3000
netstat -ano | findstr :8000

# Kill the process (Windows)
taskkill /PID <pid> /F

# Or use kill-port
npx kill-port 3000 8000
```

### Redis Connection Failed
- Make sure Redis is running: `redis-cli ping` (should return "PONG")
- Check if Redis is on port 6379
- Restart Redis if needed

### Frontend Build Errors
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Backend Import Errors
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt --upgrade
```

## Next Steps

1. **Configure your backtest** in the Web UI
2. **Run validation suite** to ensure everything is working
3. **Optimize parameters** using the CMA-ES algorithm
4. **Review results** in the metrics dashboard

For detailed documentation, see [README_v3.0.1.md](README_v3.0.1.md)

For implementation details, see [CLAUDE.md](CLAUDE.md)
