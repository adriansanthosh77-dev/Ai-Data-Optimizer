# Deployment Guide

## AI Data Optimizer - Production Deployment

This guide covers deploying the AI Data Optimizer in various production environments.

---

## Table of Contents
1. [Local Development](#local-development)
2. [Docker Deployment](#docker-deployment)
3. [Kubernetes Deployment](#kubernetes-deployment)
4. [Cloud Platforms](#cloud-platforms)
5. [Performance Tuning](#performance-tuning)
6. [Monitoring & Logging](#monitoring--logging)
7. [Security Hardening](#security-hardening)

---

## Local Development

### Prerequisites
- Python 3.8 or higher
- pip package manager
- 2GB RAM minimum
- 500MB disk space

### Setup Steps

```bash
# 1. Clone/extract project
cd ai-data-optimizer

# 2. Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# 3. Run setup verification
python setup_verify.py

# 4. Start development server
python src/api_server.py

# Server runs at: http://localhost:8000
```

### Development Configuration

Create a `.env` file:
```bash
# API Configuration
API_HOST=127.0.0.1
API_PORT=8000
API_RELOAD=true

# Processing
DEFAULT_MIN_WORDS=100
DEFAULT_MAX_WORDS=300

# Logging
LOG_LEVEL=DEBUG
```

---

## Docker Deployment

### Single Container

```bash
# Build image
docker build -t ai-optimizer:latest .

# Run container
docker run -d \
  --name ai-optimizer \
  -p 8000:8000 \
  -e API_HOST=0.0.0.0 \
  ai-optimizer:latest

# Check logs
docker logs -f ai-optimizer

# Test endpoint
curl http://localhost:8000/health
```

### Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Scale API instances
docker-compose up -d --scale ai-optimizer-api=3

# Stop services
docker-compose down
```

### Custom Docker Compose Configuration

```yaml
version: '3.8'

services:
  ai-optimizer:
    build: .
    ports:
      - "8000:8000"
    environment:
      - API_WORKERS=4
      - LOG_LEVEL=INFO
    volumes:
      - ./documents:/app/documents:ro
      - ./output:/app/output
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    
  # Optional: Add Nginx for load balancing
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - ai-optimizer
```

---

## Kubernetes Deployment

### Basic Deployment

**deployment.yaml**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ai-optimizer
  labels:
    app: ai-optimizer
spec:
  replicas: 3
  selector:
    matchLabels:
      app: ai-optimizer
  template:
    metadata:
      labels:
        app: ai-optimizer
    spec:
      containers:
      - name: api
        image: ai-optimizer:latest
        ports:
        - containerPort: 8000
        env:
        - name: API_WORKERS
          value: "2"
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 30
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: ai-optimizer-service
spec:
  selector:
    app: ai-optimizer
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

**Deploy to Kubernetes**
```bash
# Apply deployment
kubectl apply -f deployment.yaml

# Check status
kubectl get pods -l app=ai-optimizer
kubectl get svc ai-optimizer-service

# Scale deployment
kubectl scale deployment ai-optimizer --replicas=5

# View logs
kubectl logs -f deployment/ai-optimizer
```

### Horizontal Pod Autoscaler

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: ai-optimizer-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: ai-optimizer
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

---

## Cloud Platforms

### AWS (ECS/Fargate)

**Task Definition**
```json
{
  "family": "ai-optimizer",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "ai-optimizer",
      "image": "your-ecr-repo/ai-optimizer:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "API_WORKERS", "value": "2"}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/ai-optimizer",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### Google Cloud Platform (Cloud Run)

```bash
# Build and push to GCR
gcloud builds submit --tag gcr.io/PROJECT_ID/ai-optimizer

# Deploy to Cloud Run
gcloud run deploy ai-optimizer \
  --image gcr.io/PROJECT_ID/ai-optimizer \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 1Gi \
  --cpu 2 \
  --concurrency 80 \
  --min-instances 1 \
  --max-instances 10
```

### Azure (Container Instances)

```bash
# Create resource group
az group create --name ai-optimizer-rg --location eastus

# Deploy container
az container create \
  --resource-group ai-optimizer-rg \
  --name ai-optimizer \
  --image your-registry/ai-optimizer:latest \
  --cpu 2 \
  --memory 2 \
  --ports 8000 \
  --environment-variables API_WORKERS=2 \
  --dns-name-label ai-optimizer-unique
```

---

## Performance Tuning

### API Server Configuration

```bash
# Multi-worker deployment
uvicorn src.api_server:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --limit-concurrency 100 \
  --timeout-keep-alive 30
```

### Gunicorn + Uvicorn

```bash
gunicorn src.api_server:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -
```

### Resource Recommendations

| Deployment Size | CPU | RAM | Workers | Concurrent Requests |
|----------------|-----|-----|---------|---------------------|
| Small | 1 core | 512MB | 2 | 20-50 |
| Medium | 2 cores | 1GB | 4 | 50-100 |
| Large | 4 cores | 2GB | 8 | 100-200 |

---

## Monitoring & Logging

### Prometheus Metrics

Add to `api_server.py`:
```python
from prometheus_client import Counter, Histogram, generate_latest

# Metrics
request_count = Counter('requests_total', 'Total requests')
processing_time = Histogram('processing_seconds', 'Processing time')

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

### Structured Logging

```python
import logging
import json

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Log processing events
logger.info(json.dumps({
    'event': 'document_processed',
    'chunks': len(chunks),
    'quality': quality_score,
    'duration_ms': duration
}))
```

### Health Check Endpoint

Already included at `GET /health`:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "uptime_seconds": 3600
}
```

---

## Security Hardening

### 1. API Authentication

Add JWT authentication:
```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

async def verify_token(credentials = Depends(security)):
    # Verify JWT token
    if not valid_token(credentials.credentials):
        raise HTTPException(status_code=401)
    return credentials
```

### 2. Rate Limiting

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/v1/process")
@limiter.limit("10/minute")
async def process_document(request: ProcessRequest):
    # Processing logic
    pass
```

### 3. Input Validation

```python
from pydantic import validator

class ProcessRequest(BaseModel):
    text: str
    
    @validator('text')
    def validate_text_length(cls, v):
        if len(v) > 1_000_000:  # 1MB limit
            raise ValueError('Text too large')
        return v
```

### 4. CORS Configuration

Update for production:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["Authorization", "Content-Type"],
)
```

### 5. HTTPS/TLS

Use reverse proxy (Nginx):
```nginx
server {
    listen 443 ssl;
    server_name api.yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Production Checklist

### Pre-Deployment
- [ ] Run full test suite: `pytest tests/ -v`
- [ ] Update CORS origins
- [ ] Configure environment variables
- [ ] Set up logging infrastructure
- [ ] Configure monitoring/alerting
- [ ] Review security settings
- [ ] Load test the API
- [ ] Document deployment procedure

### Post-Deployment
- [ ] Verify health endpoint
- [ ] Test API endpoints
- [ ] Check logs for errors
- [ ] Monitor resource usage
- [ ] Set up backup procedures
- [ ] Configure auto-scaling
- [ ] Test rollback procedure

---

## Troubleshooting

### High Memory Usage
```bash
# Monitor memory
docker stats ai-optimizer

# Reduce worker count
export API_WORKERS=2

# Add memory limits
docker run -m 1g ai-optimizer
```

### Slow Processing
```bash
# Profile code
python -m cProfile src/api_server.py

# Optimize chunk size
DEFAULT_TARGET_WORDS=150  # Smaller chunks = faster
```

### Connection Timeouts
```bash
# Increase timeout
uvicorn src.api_server:app --timeout-keep-alive 60
```

---

## Backup & Recovery

### Data Backup
```bash
# Backup configuration
tar -czf config-backup.tar.gz *.env *.yml *.yaml

# Backup processed results
tar -czf results-backup.tar.gz /app/output/*
```

### Disaster Recovery
```bash
# Create snapshot
docker commit ai-optimizer ai-optimizer:backup

# Export image
docker save ai-optimizer:latest > ai-optimizer-backup.tar

# Restore
docker load < ai-optimizer-backup.tar
```

---

## Cost Optimization

### Cloud Costs
- Use spot instances for batch processing
- Implement auto-scaling
- Use serverless (Cloud Run, Lambda) for low traffic
- Cache frequently processed documents
- Compress API responses

### Resource Optimization
- Profile and optimize hot paths
- Use connection pooling
- Implement request batching
- Cache NLTK data in memory
- Use CDN for static assets

---

**Deployment complete! Monitor, optimize, and scale as needed.**
