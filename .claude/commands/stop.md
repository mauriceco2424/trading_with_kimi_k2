---
description: Gracefully stop all Docker containers (Backend, Frontend, Redis)
---

# Stop Alchemist Trading Lab

Please gracefully stop all Docker containers running for the Alchemist Trading Lab.

## Steps to follow:

1. **Navigate to project directory:**
   - Change to: `c:\bitcoin_trading\trading_with_K2`

2. **Check running containers:**
   - Run: `docker-compose ps`
   - Show the user which containers are currently running

3. **Stop all services gracefully:**
   - Run: `docker-compose down`
   - This will:
     - Stop all containers (Redis, Backend, Frontend)
     - Remove containers
     - Preserve volumes (data, logs persist)
   - Wait for graceful shutdown (up to 10 seconds per container)

4. **Verify shutdown:**
   - Run: `docker-compose ps`
   - Should show no running containers
   - Or show: "no containers"

5. **Report Status:**
   - Confirm all services have been stopped
   - Remind user that data is preserved in volumes
   - Next start will be faster (images are cached)

## Alternative Commands:

**Stop without removing containers:**
```bash
docker-compose stop
```
Use this if you want to restart quickly with `docker-compose start`

**Stop and remove volumes (DESTRUCTIVE):**
```bash
docker-compose down -v
```
⚠️ This deletes the database and all cached data!

**Stop and remove images:**
```bash
docker-compose down --rmi all
```
Use this to free up disk space (will rebuild on next start)

## Notes:
- **Graceful Shutdown:** Containers have 10 seconds to finish operations before force-kill
- **Data Persistence:** Database, logs, and cached data are preserved in Docker volumes
- **Quick Restart:** Use `docker-compose start` to restart stopped containers
- **Full Cleanup:** Use `docker-compose down -v --rmi all` to remove everything
