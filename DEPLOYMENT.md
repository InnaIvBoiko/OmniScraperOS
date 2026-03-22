# OmniScraper OS - Deployment Guide

## Development Setup

### Prerequisites
- Python 3.11+
- PostgreSQL 12+
- API keys for external services:
  - [SerpApi](https://serpapi.com/)
  - [Google Cloud Console](https://console.cloud.google.com/) (Custom Search + YouTube)

### Environment Setup

1. **Clone Repository**
   ```bash
   git clone https://github.com/yourname/OmniScraperOS.git
   cd OmniScraperOS
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   # or
   .venv\Scripts\activate     # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Database Setup**
   ```bash
   # macOS with Homebrew
   brew install postgresql@16
   brew services start postgresql@16
   createdb omniscraper

   # Ubuntu/Debian
   sudo apt update
   sudo apt install postgresql postgresql-contrib
   sudo systemctl start postgresql
   sudo -u postgres createdb omniscraper

   # Docker
   docker run --name postgres-omniscraper \
     -e POSTGRES_DB=omniscraper \
     -e POSTGRES_USER=postgres \
     -e POSTGRES_PASSWORD=password \
     -p 5432:5432 -d postgres:16
   ```

5. **Environment Configuration**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys and database URL
   ```

   Example `.env`:
   ```env
   DATABASE_URL=postgresql://postgres:password@localhost:5432/omniscraper
   SERPAPI_KEY=your_serpapi_key_here
   GOOGLE_API_KEY=your_google_api_key
   GOOGLE_CSE_ID=your_custom_search_engine_id
   YOUTUBE_API_KEY=your_youtube_api_key
   SECRET_KEY=your_random_secret_key_hex
   ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8000
   ```

6. **Run Application**
   ```bash
   # Terminal 1 - FastAPI Backend
   uvicorn main:app --reload --port 8001

   # Terminal 2 - Reflex Frontend
   reflex run --frontend-port 3000 --backend-port 8000
   ```

## Production Deployment

### Docker Deployment

1. **Create Dockerfile**
   ```dockerfile
   # Backend Dockerfile
   FROM python:3.11-slim

   WORKDIR /app

   # Install system dependencies
   RUN apt-get update && apt-get install -y \
       gcc \
       && rm -rf /var/lib/apt/lists/*

   # Install Python dependencies
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   # Copy application code
   COPY . .

   # Expose port
   EXPOSE 8001

   # Start command
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
   ```

2. **Docker Compose Setup**
   ```yaml
   version: '3.8'

   services:
     postgres:
       image: postgres:16
       environment:
         POSTGRES_DB: omniscraper
         POSTGRES_USER: postgres
         POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
       volumes:
         - postgres_data:/var/lib/postgresql/data
       ports:
         - "5432:5432"
       healthcheck:
         test: ["CMD-SHELL", "pg_isready -U postgres"]
         interval: 10s
         timeout: 5s
         retries: 5

     backend:
       build: .
       environment:
         DATABASE_URL: postgresql://postgres:${POSTGRES_PASSWORD}@postgres:5432/omniscraper
         SERPAPI_KEY: ${SERPAPI_KEY}
         GOOGLE_API_KEY: ${GOOGLE_API_KEY}
         GOOGLE_CSE_ID: ${GOOGLE_CSE_ID}
         YOUTUBE_API_KEY: ${YOUTUBE_API_KEY}
         SECRET_KEY: ${SECRET_KEY}
         ALLOWED_ORIGINS: ${ALLOWED_ORIGINS}
       ports:
         - "8001:8001"
       depends_on:
         postgres:
           condition: service_healthy

     frontend:
       build:
         context: .
         dockerfile: Dockerfile.frontend
       ports:
         - "3000:3000"
       environment:
         REFLEX_BACKEND_URL: http://backend:8001
       depends_on:
         - backend

   volumes:
     postgres_data:
   ```

3. **Frontend Dockerfile**
   ```dockerfile
   # Frontend Dockerfile
   FROM python:3.11-slim

   WORKDIR /app

   # Install Node.js for Reflex frontend compilation
   RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash - \
       && apt-get install -y nodejs

   # Install Python dependencies
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   # Copy application code
   COPY . .

   # Initialize Reflex
   RUN reflex init

   # Expose port
   EXPOSE 3000

   # Start command
   CMD ["reflex", "run", "--frontend-port", "3000", "--backend-port", "8000"]
   ```

### Nginx Reverse Proxy

```nginx
# /etc/nginx/sites-available/omniscraper
server {
    listen 80;
    server_name your-domain.com;

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains";

    # Frontend (Reflex)
    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }

    # Backend API (FastAPI)
    location /api/ {
        proxy_pass http://127.0.0.1:8001;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Health check
    location /health {
        proxy_pass http://127.0.0.1:8001;
    }

    # Static files caching
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
        proxy_pass http://127.0.0.1:3000;
    }
}
```

### SSL/TLS with Let's Encrypt

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d your-domain.com

# Auto-renewal cron job
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### Systemd Services

1. **Backend Service**
   ```ini
   # /etc/systemd/system/omniscraper-backend.service
   [Unit]
   Description=OmniScraper OS Backend
   After=network.target postgresql.service
   Wants=postgresql.service

   [Service]
   Type=exec
   User=omniscraper
   Group=omniscraper
   WorkingDirectory=/opt/omniscraper
   Environment=PATH=/opt/omniscraper/.venv/bin
   EnvironmentFile=/opt/omniscraper/.env
   ExecStart=/opt/omniscraper/.venv/bin/uvicorn main:app --host 127.0.0.1 --port 8001
   Restart=always
   RestartSec=5

   [Install]
   WantedBy=multi-user.target
   ```

2. **Frontend Service**
   ```ini
   # /etc/systemd/system/omniscraper-frontend.service
   [Unit]
   Description=OmniScraper OS Frontend
   After=network.target omniscraper-backend.service
   Wants=omniscraper-backend.service

   [Service]
   Type=exec
   User=omniscraper
   Group=omniscraper
   WorkingDirectory=/opt/omniscraper
   Environment=PATH=/opt/omniscraper/.venv/bin
   EnvironmentFile=/opt/omniscraper/.env
   ExecStart=/opt/omniscraper/.venv/bin/reflex run --frontend-port 3000 --backend-port 8000
   Restart=always
   RestartSec=5

   [Install]
   WantedBy=multi-user.target
   ```

3. **Enable Services**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable omniscraper-backend omniscraper-frontend
   sudo systemctl start omniscraper-backend omniscraper-frontend
   ```

## Cloud Deployment Options

### AWS Deployment

1. **EC2 Instance Setup**
   - Launch Ubuntu 22.04 LTS instance
   - Configure security groups (ports 22, 80, 443)
   - Set up Elastic IP for static IP address

2. **RDS PostgreSQL**
   ```bash
   # Create RDS instance
   aws rds create-db-instance \
     --db-instance-identifier omniscraper-db \
     --db-instance-class db.t3.micro \
     --engine postgres \
     --master-username postgres \
     --master-user-password your-password \
     --allocated-storage 20
   ```

3. **Environment Variables**
   ```env
   DATABASE_URL=postgresql://postgres:password@omniscraper-db.xxxxx.us-west-2.rds.amazonaws.com:5432/omniscraper
   ```

### Digital Ocean App Platform

```yaml
# .do/app.yaml
name: omniscraper-os
services:
- name: backend
  source_dir: /
  github:
    repo: yourname/OmniScraperOS
    branch: main
  run_command: uvicorn main:app --host 0.0.0.0 --port 8080
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  routes:
  - path: /api
  - path: /health
  envs:
  - key: DATABASE_URL
    value: ${db.DATABASE_URL}
  - key: SERPAPI_KEY
    value: ${SERPAPI_KEY}
    type: SECRET

- name: frontend
  source_dir: /
  github:
    repo: yourname/OmniScraperOS
    branch: main
  run_command: reflex run --frontend-port 8080
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  routes:
  - path: /

databases:
- name: db
  engine: PG
  num_nodes: 1
  size: basic-xs
```

### Heroku Deployment

1. **Procfile**
   ```
   release: python -c "from app.core.database import Base, engine; Base.metadata.create_all(bind=engine)"
   web: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

2. **Requirements**
   Add to `requirements.txt`:
   ```
   psycopg2-binary
   gunicorn
   ```

3. **Deploy Commands**
   ```bash
   heroku create omniscraper-os
   heroku addons:create heroku-postgresql:hobby-dev
   heroku config:set SERPAPI_KEY=your_key
   heroku config:set GOOGLE_API_KEY=your_key
   # ... other environment variables
   git push heroku main
   ```

## Monitoring & Logging

### Application Monitoring

1. **Health Checks**
   ```python
   # Add to main.py
   @app.middleware("http")
   async def log_requests(request: Request, call_next):
       start_time = time.time()
       response = await call_next(request)
       process_time = time.time() - start_time
       logger.info(f"{request.method} {request.url} - {response.status_code} - {process_time:.2f}s")
       return response
   ```

2. **Structured Logging**
   ```python
   import structlog
   
   logger = structlog.get_logger(__name__)
   
   # Log with context
   logger.info("Job search completed", 
               query=query, 
               results_count=len(results), 
               duration=duration)
   ```

### Error Tracking

```python
# Install Sentry
pip install sentry-sdk[fastapi]

# Add to main.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[FastApiIntegration(auto_enable=False)],
    traces_sample_rate=0.1,
)
```

### Performance Monitoring

```python
# Add Prometheus metrics
pip install prometheus-fastapi-instrumentator

from prometheus_fastapi_instrumentator import Instrumentator

instrumentator = Instrumentator()
instrumentator.instrument(app).expose(app)
```

## Backup & Recovery

### Database Backup

```bash
#!/bin/bash
# backup-db.sh
BACKUP_DIR="/opt/backups/omniscraper"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/omniscraper_$TIMESTAMP.sql"

mkdir -p $BACKUP_DIR
pg_dump $DATABASE_URL > $BACKUP_FILE
gzip $BACKUP_FILE

# Cleanup old backups (keep 30 days)
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
```

### Automated Backups

```bash
# Add to crontab
0 2 * * * /opt/omniscraper/scripts/backup-db.sh
```

## Security Considerations

### Production Checklist

- [ ] Use HTTPS with valid SSL certificate
- [ ] Set secure environment variables (not in code)
- [ ] Configure proper CORS origins
- [ ] Enable database connection encryption
- [ ] Set up firewall rules (only allow necessary ports)
- [ ] Regular security updates for OS and dependencies
- [ ] Monitor for vulnerabilities with tools like Safety
- [ ] Implement rate limiting if needed
- [ ] Use secrets management service (AWS Secrets Manager, etc.)
- [ ] Regular backup testing and recovery procedures

### Environment Variables Security

```bash
# Use secrets management
export DATABASE_URL=$(aws secretsmanager get-secret-value --secret-id prod/omniscraper/db --query SecretString --output text)
```

## Scaling Considerations

### Horizontal Scaling

1. **Load Balancer Configuration**
   ```nginx
   upstream backend {
       server 127.0.0.1:8001;
       server 127.0.0.1:8002;
       server 127.0.0.1:8003;
   }
   ```

2. **Database Connection Pooling**
   ```python
   # In config.py
   engine = create_engine(
       DATABASE_URL,
       pool_size=20,
       max_overflow=30,
       pool_pre_ping=True,
       pool_recycle=3600
   )
   ```

### Caching Strategy

```python
# Install Redis
pip install redis

# Add caching layer
import redis
from functools import wraps

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cache_response(expire_time=300):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            cached = redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
            
            result = await func(*args, **kwargs)
            redis_client.setex(cache_key, expire_time, json.dumps(result))
            return result
        return wrapper
    return decorator
```
