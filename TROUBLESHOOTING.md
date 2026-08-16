# Troubleshooting Guide

## Container Startup Issues

If the operations-api or optimization-engine containers won't stay running, follow these steps:

### 1. Check Container Logs
```bash
# View all container logs
docker-compose logs

# View specific service logs
docker-compose logs operations-api
docker-compose logs optimization-engine
docker-compose logs database
```

### 2. Common Issues and Solutions

#### Database Connection Issues
**Problem**: Services can't connect to the database
**Solution**: The services now have built-in retry logic. If issues persist:
- Check database is healthy: `docker-compose ps database`
- Verify database logs: `docker-compose logs database`
- Ensure database initialization completed successfully

#### Port Conflicts
**Problem**: Ports 5432, 8000, 8001, 8002, or 80 are already in use
**Solution**: 
```bash
# Change ports in docker-compose.yml
ports:
  - "5433:5432"  # Use different host port
```

#### Build Failures
**Problem**: Container build fails
**Solution**:
```bash
# Clean build
docker-compose down
docker system prune -f
docker-compose build --no-cache
docker-compose up -d
```

### 3. Manual Startup Process

If automated startup fails, start services manually in order:

```bash
# Start database only
docker-compose up -d database

# Wait for database to be healthy (check with docker-compose ps)

# Start operations API
docker-compose up -d operations-api

# Wait for API to be healthy

# Start optimization engine
docker-compose up -d optimization-engine

# Wait for optimizer to be healthy

# Start event simulator
docker-compose up -d event-simulator

# Start web UI
docker-compose up -d web-ui
```

### 4. Health Check Verification

```bash
# Check all service health
docker-compose ps

# Test API health endpoint
curl http://localhost:8000/health
curl http://localhost:8001/health
curl http://localhost:8002/health

# Test web UI
curl http://localhost
```

### 5. Database Initialization Issues

If database doesn't initialize properly:

```bash
# Recreate database volume
docker-compose down -v
docker-compose up -d database
```

### 6. Resource Issues

If containers exit due to memory/CPU constraints:

```bash
# Check system resources
docker stats

# Add resource limits to docker-compose.yml
services:
  operations-api:
    deploy:
      resources:
        limits:
          cpus: '0.5'
          memory: 512M
```

## Getting Help

If issues persist after trying these solutions:

1. Check the main README.md for architecture overview
2. Review Docker Compose configuration in docker-compose.yml
3. Examine individual service Dockerfiles
4. Check application logs for specific error messages

## Development Tips

### Running Services Individually

For development, you can run services outside Docker:

```bash
# Start database
cd database
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:15-alpine

# Import schema and data
docker exec -i <container_id> psql -U postgres -d army_readiness < schema.sql
docker exec -i <container_id> psql -U postgres -d army_readiness < seed-data.sql

# Run Python services locally
cd operations-api
pip install -r requirements.txt
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/army_readiness"
python main.py
```

### Debug Mode

Enable debug logging by modifying the CMD in Dockerfiles:

```dockerfile
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--log-level", "debug"]
```
