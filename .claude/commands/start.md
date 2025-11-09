---
description: Start all services (Redis, Backend, Frontend) using Docker Compose and open the Web UI in browser
---

# Start Alchemist Trading Lab

Please start all required services for the Alchemist Trading Lab using Docker Compose and open the Web UI in the default browser.

## Steps to follow:

1. **Check if Docker Desktop is running:**
   - Run: `docker ps`
   - If it fails with "cannot connect", Docker Desktop is not running
   - Inform the user to start Docker Desktop and wait 10-20 seconds for it to initialize
   - On Windows: Look for Docker Desktop in the system tray or Start Menu

2. **Navigate to project directory:**
   - Change to: `c:\bitcoin_trading\trading_with_K2`

3. **Check if services are already running:**
   - Run: `docker-compose ps`
   - If any containers are already running, inform the user
   - If they want to restart, run: `docker-compose down` first

4. **Start all services with Docker Compose:**
   - Run: `docker-compose up -d --build`
   - This will:
     - Build Docker images for backend and frontend (first time only, ~5 minutes)
     - Start Redis container
     - Start Backend API container (port 8000)
     - Start Frontend UI container (port 3000)
   - Wait 30 seconds for all services to initialize

5. **Check service health:**
   - Run: `docker-compose ps`
   - All services should show "healthy" status
   - If any service is unhealthy, show logs: `docker-compose logs [service-name]`

6. **Verify connectivity:**
   - Test backend: `curl http://localhost:8000/health`
   - Should return JSON with status: "healthy"

7. **Open the Browser:**
   - Open `http://localhost:3000` in the default browser
   - The dashboard should be visible

8. **Report Status:**
   - Show which services are running (from `docker-compose ps`)
   - Show the URLs:
     - 🎨 Frontend Dashboard: http://localhost:3000
     - 🔧 Backend API: http://localhost:8000
     - 📚 API Docs: http://localhost:8000/docs
     - 📊 Health Check: http://localhost:8000/health
   - Inform the user they can now use the Web UI to configure and run backtests

## Notes:
- **First Run:** Building Docker images takes 5-10 minutes (downloads dependencies)
- **Subsequent Runs:** Starting services takes ~30 seconds (uses cached images)
- **Data Persistence:** Database and logs are stored in volumes and persist across restarts
- **Stopping:** Use the `/stop` command to shut down all services gracefully
- **Logs:** View logs with `docker-compose logs -f` or `docker-compose logs [service-name]`
- **Rebuilding:** If code changes, run `docker-compose up -d --build` to rebuild images

## Troubleshooting:
- If ports 3000 or 8000 are already in use, run: `docker-compose down` to stop existing containers
- If Docker Desktop is not running, start it from the Start Menu or system tray
- If builds fail, check Docker has enough resources (Settings > Resources > 4GB+ RAM recommended)
