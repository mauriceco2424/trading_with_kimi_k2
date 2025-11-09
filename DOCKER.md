# 🐳 Alchemist Trading Lab v3.0.1 - Docker Guide

## What You Get With Docker

Docker provides a complete, isolated environment for the entire application stack:

```
┌─────────────────────────────────────────┐
│         Docker Compose Stack            │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────┐  ┌──────────────┐   │
│  │   Frontend   │  │   Backend    │   │
│  │   React UI   │  │  FastAPI     │   │
│  │  Port 3000   │  │  Port 8000   │   │
│  └──────┬───────┘  └──────┬───────┘   │
│         │                  │           │
│         └──────┬───────────┘           │
│                │                       │
│         ┌──────┴───────┐              │
│         │    Redis     │              │
│         │ Task Queue   │              │
│         │  Port 6379   │              │
│         └──────────────┘              │
│                                         │
│  Persistent Volumes:                   │
│  • redis-data (Redis persistence)      │
│  • ./backend/data (SQLite database)    │
│  • ./backend/logs (Application logs)   │
│  • ./backend/reports (PDF reports)     │
│                                         │
└─────────────────────────────────────────┘
```

## Architecture

### Services

1. **Redis Container**
   - Image: `redis:7-alpine`
   - Role: Task queue for background jobs
   - Port: 6379
   - Data: Persisted to `redis-data` volume

2. **Backend Container**
   - Built from: `backend/Dockerfile`
   - Base: `python:3.11-slim`
   - Role: FastAPI REST API + WebSocket server
   - Port: 8000
   - Volumes:
     - `./backend/data` → `/app/data` (database)
     - `./backend/logs` → `/app/logs` (logs)
     - `./backend/reports` → `/app/reports` (PDF reports)
     - `./backend/config` → `/app/config` (read-only configs)

3. **Frontend Container**
   - Built from: `frontend/Dockerfile`
   - Base: `node:18-slim` (multi-stage build)
   - Role: Serve optimized React build
   - Port: 3000
   - Build: Production-optimized (Vite build → serve)

### Network

All services communicate on a private `alchemist-network` bridge network:
- Frontend → Backend: `http://backend:8000`
- Backend → Redis: `redis://redis:6379`
- External access: Ports 3000 and 8000 exposed to host

### Health Checks

Each service has health checks to ensure proper startup order:
- **Redis**: `redis-cli ping` every 10s
- **Backend**: `curl http://localhost:8000/health` every 30s
- **Frontend**: `curl http://localhost:3000` every 30s

Startup sequence: Redis → Backend → Frontend

## Quick Commands

### Start Everything
```bash
# First time (builds images):
docker-compose up -d --build

# Subsequent runs (uses cached images):
docker-compose up -d
```

### Stop Everything
```bash
# Stop and remove containers (keeps data):
docker-compose down

# Stop and remove volumes (DELETES DATA):
docker-compose down -v
```

### View Logs
```bash
# All services:
docker-compose logs -f

# Specific service:
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f redis

# Last 100 lines:
docker-compose logs --tail=100 backend
```

### Check Status
```bash
# Show running containers:
docker-compose ps

# Show resource usage:
docker stats
```

### Restart Services
```bash
# Restart all:
docker-compose restart

# Restart one service:
docker-compose restart backend
```

### Rebuild After Code Changes
```bash
# Rebuild and restart:
docker-compose up -d --build

# Rebuild specific service:
docker-compose up -d --build backend
```

### Shell Access
```bash
# Backend container:
docker-compose exec backend bash

# Frontend container:
docker-compose exec frontend sh

# Redis CLI:
docker-compose exec redis redis-cli
```

## Development Workflow

### Option 1: Full Docker (Production-like)
All services in Docker. Best for testing production deployment.

```bash
# Start
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

**Pros:**
- ✅ Identical to production
- ✅ Isolated environment
- ✅ No local dependencies needed

**Cons:**
- ❌ Slower rebuild on code changes
- ❌ More complex debugging

### Option 2: Hybrid (Backend/Frontend Local, Redis in Docker)
Run Redis in Docker, but backend/frontend locally for faster iteration.

```bash
# Start only Redis
docker-compose up -d redis

# Backend (in separate terminal)
cd backend
source venv/bin/activate
uvicorn src.main:app --reload

# Frontend (in separate terminal)
cd frontend
npm run dev
```

**Pros:**
- ✅ Fast hot-reload on code changes
- ✅ Easier debugging
- ✅ Direct file access

**Cons:**
- ❌ Need local Python/Node.js setup
- ❌ Different from production

### Recommended Approach

**During Development:** Use Hybrid (Option 2)
- Fast iteration
- Easy debugging
- Hot reload

**Before Deployment:** Test with Full Docker (Option 1)
- Validate Docker build
- Test production configuration
- Verify networking

## Troubleshooting

### Issue: "Cannot connect to Docker daemon"
**Cause:** Docker Desktop not running

**Solution:**
```bash
# Windows: Start Docker Desktop from Start Menu
# Wait 10-20 seconds for initialization
# Test: docker ps
```

### Issue: "port is already allocated"
**Cause:** Port 3000, 8000, or 6379 already in use

**Solution:**
```bash
# Find what's using the port (Windows):
netstat -ano | findstr :3000
netstat -ano | findstr :8000
netstat -ano | findstr :6379

# Kill the process:
taskkill /PID <pid> /F

# Or stop conflicting containers:
docker-compose down
```

### Issue: Build fails with "No space left on device"
**Cause:** Docker running out of disk space

**Solution:**
```bash
# Clean up unused images:
docker system prune -a

# Remove stopped containers:
docker container prune

# Remove unused volumes:
docker volume prune
```

### Issue: Frontend shows "Cannot connect to backend"
**Cause:** Backend not healthy yet or network issue

**Solution:**
```bash
# Check backend health:
docker-compose logs backend
curl http://localhost:8000/health

# Check network:
docker network inspect trading_with_k2_alchemist-network

# Restart backend:
docker-compose restart backend
```

### Issue: Backend shows "Redis connection refused"
**Cause:** Redis not started or unhealthy

**Solution:**
```bash
# Check Redis status:
docker-compose ps redis

# Test Redis:
docker-compose exec redis redis-cli ping

# Restart Redis:
docker-compose restart redis
```

### Issue: Database locked errors
**Cause:** Multiple processes accessing SQLite

**Solution:**
```bash
# Stop all containers:
docker-compose down

# Remove database lock:
rm backend/data/alchemist.db-journal

# Restart:
docker-compose up -d
```

## Performance Tuning

### Resource Allocation

Docker Desktop → Settings → Resources:
- **CPU:** 4+ cores recommended
- **Memory:** 4-8 GB recommended
- **Swap:** 2 GB
- **Disk:** 20+ GB free space

### Build Optimization

The Dockerfiles use multi-stage builds and layer caching:
- Only copy `requirements.txt` / `package.json` first
- Install dependencies (cached layer)
- Copy source code (rebuilt on changes)

### Volume Performance

On Windows, use WSL 2 backend for better volume performance:
- Docker Desktop → Settings → General → Use WSL 2 based engine

## Security Notes

### Non-root Users
Both containers run as non-root user `alchemist` (UID 1000) for security.

### Read-only Configs
Configuration files are mounted read-only (`:ro` flag).

### Network Isolation
Services communicate on private bridge network, only exposed ports are accessible from host.

### Secrets Management
Don't commit `.env` file! Use Docker secrets or environment variables:

```yaml
# In docker-compose.yml:
environment:
  - BINANCE_API_KEY=${BINANCE_API_KEY}
  - BINANCE_API_SECRET=${BINANCE_API_SECRET}
```

```bash
# In .env file (gitignored):
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here
```

## Production Deployment

### With Docker Compose (Single Server)
```bash
# Build production images:
docker-compose -f docker-compose.prod.yml build

# Start in detached mode:
docker-compose -f docker-compose.prod.yml up -d

# Enable auto-restart:
docker update --restart=unless-stopped $(docker ps -q)
```

### With Kubernetes (Scalable)
See `k8s/` directory for Kubernetes manifests (not included in v3.0.1).

## Data Backup

### Backup Database
```bash
# Stop backend to ensure consistency:
docker-compose stop backend

# Copy database:
docker cp alchemist-backend:/app/data/alchemist.db ./backup_$(date +%Y%m%d).db

# Restart:
docker-compose start backend
```

### Backup Redis
```bash
# Trigger Redis save:
docker-compose exec redis redis-cli BGSAVE

# Copy dump:
docker cp alchemist-redis:/data/dump.rdb ./redis_backup_$(date +%Y%m%d).rdb
```

### Backup Volumes
```bash
# Export all volumes:
docker run --rm -v trading_with_k2_redis-data:/data -v $(pwd):/backup alpine tar czf /backup/redis-data.tar.gz -C /data .
```

## Monitoring

### Resource Usage
```bash
# Real-time stats:
docker stats

# Container resource limits:
docker-compose config
```

### Health Status
```bash
# All services:
docker-compose ps

# Backend health:
curl http://localhost:8000/health

# Frontend health:
curl http://localhost:3000
```

### Prometheus Metrics
Access metrics at: http://localhost:8000/api/metrics

(Future: Grafana dashboard for visualization)

## Next Steps

1. **Start Docker Desktop** if not running
2. **Run `/start`** to launch everything
3. **Access dashboard** at http://localhost:3000
4. **View API docs** at http://localhost:8000/docs
5. **Monitor logs** with `docker-compose logs -f`

For usage instructions, see [QUICKSTART.md](QUICKSTART.md)

For implementation details, see [CLAUDE.md](CLAUDE.md)
