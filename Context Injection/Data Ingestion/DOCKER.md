# Docker Setup Guide

## Quick Start with Docker

### 1. Prerequisites
- Docker installed on your system
- Docker Compose (usually included with Docker Desktop)

### 2. Environment Setup
Copy the example environment file and configure your variables:
```bash
cp .env.example .env
# Edit .env with your actual API keys and database credentials
```

### 3. Build and Run with Docker Compose (Recommended)
```bash
# Build and start the application
docker-compose up --build

# Run in detached mode (background)
docker-compose up -d --build

# View logs
docker-compose logs -f

# Stop the application
docker-compose down
```

### 4. Build and Run with Docker Only
```bash
# Build the image
docker build -t ci-pipeline-backend .

# Run the container
docker run -p 8000:8000 --env-file .env ci-pipeline-backend

# Run in detached mode
docker run -d -p 8000:8000 --env-file .env --name rag-pipeline ci-pipeline-backend
```

### 5. Production Deployment
For production, use the optimized Dockerfile:
```bash
# Build production image
docker build -f Dockerfile.prod -t ci-pipeline-backend:prod .

# Run production container
docker run -d -p 8000:8000 --env-file .env --name rag-pipeline-prod ci-pipeline-backend:prod
```

### 6. Development with Volume Mounting
For development with live code reload:
```bash
# Start with volume mounting (code changes reflect immediately)
docker-compose up --build

# The docker-compose.yml already includes volume mounting for development
```

## Docker Commands Reference

### Container Management
```bash
# List running containers
docker ps

# Stop container
docker stop rag-pipeline

# Remove container
docker rm rag-pipeline

# View container logs
docker logs rag-pipeline

# Execute commands in running container
docker exec -it rag-pipeline bash
```

### Image Management
```bash
# List images
docker images

# Remove image
docker rmi ci-pipeline-backend

# Prune unused images
docker image prune
```

### Health Check
The application includes a health check endpoint. You can test it:
```bash
curl http://localhost:8000/
```

## Environment Variables

Required environment variables (set in `.env` file):
- `COHERE_API_KEY`: Your Cohere API key for embeddings
- `SUPABASE_HOST`: Database host
- `SUPABASE_PORT`: Database port (default: 6543)
- `SUPABASE_DB`: Database name (default: postgres)
- `SUPABASE_USER`: Database username
- `SUPABASE_PASSWORD`: Database password

## Troubleshooting

### Common Issues
1. **Port already in use**: Change the port mapping in docker-compose.yml
2. **Environment variables not loaded**: Ensure .env file exists and is properly formatted
3. **Database connection failed**: Verify database credentials in .env file

### Debug Mode
To run the container with debug information:
```bash
docker run -it --env-file .env ci-pipeline-backend bash
```