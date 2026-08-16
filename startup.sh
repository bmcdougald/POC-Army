#!/bin/bash

echo "Starting Unit Readiness Operations Center..."
echo "============================================"

# Function to check if a service is healthy
check_service_health() {
    local service_name=$1
    local max_attempts=30
    local attempt=1
    
    echo "Checking $service_name health..."
    
    while [ $attempt -le $max_attempts ]; do
        if docker-compose ps | grep -q "$service_name.*healthy\|$service_name.*Up"; then
            echo "✓ $service_name is healthy"
            return 0
        else
            echo "  Attempt $attempt/$max_attempts: $service_name not ready yet..."
            sleep 2
            ((attempt++))
        fi
    done
    
    echo "✗ $service_name failed to become healthy"
    return 1
}

# Stop any existing containers
echo "Stopping existing containers..."
docker-compose down

# Build and start services
echo "Building and starting services..."
docker-compose up --build -d

# Wait for database
echo "Waiting for database to be ready..."
check_service_health "army-readiness-db" || exit 1

# Wait for operations API
echo "Waiting for operations API..."
check_service_health "army-readiness-api" || exit 1

# Wait for optimization engine
echo "Waiting for optimization engine..."
check_service_health "army-readiness-optimizer" || exit 1

# Wait for event simulator
echo "Waiting for event simulator..."
check_service_health "army-readiness-events" || exit 1

# Wait for web UI
echo "Waiting for web UI..."
check_service_health "army-readiness-ui" || exit 1

echo "============================================"
echo "✓ All services are healthy!"
echo "============================================"
echo "Access the application at: http://localhost"
echo ""
echo "View logs with: docker-compose logs -f"
echo "Stop services with: docker-compose down"
