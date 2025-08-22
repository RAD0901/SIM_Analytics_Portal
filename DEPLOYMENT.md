# SIM Analytics Platform - Production Deployment Guide

## Overview
This guide covers deploying the SIM Analytics Platform to a production environment using Docker and Docker Compose.

## Prerequisites

### System Requirements
- Docker Engine 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum (8GB recommended)
- 20GB disk space minimum (50GB recommended)
- Ubuntu 20.04+ / CentOS 8+ / similar Linux distribution

### Domain and SSL
- Domain name pointing to server
- SSL certificate (Let's Encrypt recommended)
- Reverse proxy (Nginx recommended)

## Production Environment Setup

### 1. Server Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Create application directory
sudo mkdir -p /opt/sim-analytics
sudo chown $USER:$USER /opt/sim-analytics
cd /opt/sim-analytics
```

### 2. Clone and Configure Application

```bash
# Clone repository
git clone <repository-url> .

# Create production environment file
cp .env.docker .env.production
```

### 3. Production Environment Configuration

Edit `.env.production`:

```bash
# Application Environment
NODE_ENV=production
PYTHON_ENV=production

# Database Configuration
POSTGRES_DB=sim_analytics_prod
POSTGRES_USER=sim_analytics_user
POSTGRES_PASSWORD=<STRONG_PASSWORD>
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Redis Configuration
REDIS_URL=redis://redis:6379/0

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_SECRET_KEY=<GENERATE_STRONG_SECRET>

# Frontend Configuration
REACT_APP_API_URL=https://api.yourdomain.com
REACT_APP_ENVIRONMENT=production

# Email Configuration (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@domain.com
SMTP_PASSWORD=<EMAIL_PASSWORD>
SMTP_USE_TLS=true

# Security
ALLOWED_HOSTS=yourdomain.com,api.yourdomain.com
CORS_ORIGINS=https://yourdomain.com

# File Storage
UPLOAD_MAX_SIZE=100MB
DATA_RETENTION_DAYS=365

# Monitoring
LOG_LEVEL=INFO
ENABLE_METRICS=true
```

### 4. Production Docker Compose

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  db:
    image: postgres:15-alpine
    restart: unless-stopped
    environment:
      POSTGRES_DB: ${POSTGRES_DB}
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backend/scripts/init_db.sql:/docker-entrypoint-initdb.d/init_db.sql
    networks:
      - app-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Redis Cache
  redis:
    image: redis:7-alpine
    restart: unless-stopped
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    networks:
      - app-network
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Backend API
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
      target: production
    restart: unless-stopped
    environment:
      - NODE_ENV=production
      - POSTGRES_HOST=db
      - REDIS_URL=redis://redis:6379/0
    env_file:
      - .env.production
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - upload_data:/app/uploads
      - ./logs:/app/logs
    networks:
      - app-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Frontend Web App
  frontend:
    build:
      context: .
      dockerfile: frontend.Dockerfile
      target: production
      args:
        - REACT_APP_API_URL=${REACT_APP_API_URL}
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      backend:
        condition: service_healthy
    volumes:
      - ./nginx/ssl:/etc/nginx/ssl:ro
      - ./nginx/nginx.prod.conf:/etc/nginx/nginx.conf:ro
    networks:
      - app-network
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Database Administration (Optional)
  adminer:
    image: adminer:latest
    restart: unless-stopped
    environment:
      ADMINER_DEFAULT_SERVER: db
    networks:
      - app-network
    profiles:
      - admin

volumes:
  postgres_data:
    driver: local
  redis_data:
    driver: local
  upload_data:
    driver: local

networks:
  app-network:
    driver: bridge
```

### 5. Production Nginx Configuration

Create `nginx/nginx.prod.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    # Logging
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';

    access_log /var/log/nginx/access.log main;
    error_log /var/log/nginx/error.log warn;

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubdomains";

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss application/json;

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=upload:10m rate=1r/s;

    # Upstream backend
    upstream backend {
        server backend:8000;
    }

    # HTTP to HTTPS redirect
    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;
        return 301 https://$server_name$request_uri;
    }

    # Main application server
    server {
        listen 443 ssl http2;
        server_name yourdomain.com www.yourdomain.com;

        # SSL configuration
        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
        ssl_prefer_server_ciphers off;

        # Frontend static files
        location / {
            root /usr/share/nginx/html;
            index index.html index.htm;
            try_files $uri $uri/ /index.html;
            
            # Cache static assets
            location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
                expires 1y;
                add_header Cache-Control "public, immutable";
            }
        }

        # API endpoints
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # Timeout settings
            proxy_connect_timeout 60s;
            proxy_send_timeout 60s;
            proxy_read_timeout 60s;
        }

        # File upload endpoint
        location /api/upload {
            limit_req zone=upload burst=5 nodelay;
            client_max_body_size 100M;
            
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # Extended timeouts for large uploads
            proxy_connect_timeout 300s;
            proxy_send_timeout 300s;
            proxy_read_timeout 300s;
        }

        # Health check
        location /health {
            return 200 "OK";
            add_header Content-Type text/plain;
        }
    }
}
```

## Deployment Steps

### 1. Build and Start Services

```bash
# Generate secrets
export API_SECRET_KEY=$(openssl rand -hex 32)
echo "API_SECRET_KEY=$API_SECRET_KEY" >> .env.production

# Build and start production services
docker-compose -f docker-compose.prod.yml --env-file .env.production up -d

# Check service status
docker-compose -f docker-compose.prod.yml ps
```

### 2. Initialize Database

```bash
# Run database migrations and seed data
docker-compose -f docker-compose.prod.yml exec backend python scripts/seed_database.py --env production

# Create admin user
docker-compose -f docker-compose.prod.yml exec backend python scripts/create_admin.py
```

### 3. SSL Certificate Setup (Let's Encrypt)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Stop nginx temporarily
docker-compose -f docker-compose.prod.yml stop frontend

# Generate certificate
sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com

# Copy certificates to nginx directory
sudo mkdir -p ./nginx/ssl
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem ./nginx/ssl/
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem ./nginx/ssl/
sudo chown $USER:$USER ./nginx/ssl/*

# Restart frontend with SSL
docker-compose -f docker-compose.prod.yml up -d frontend
```

### 4. Setup Automatic SSL Renewal

```bash
# Create renewal script
sudo tee /opt/sim-analytics/renew-ssl.sh << 'EOF'
#!/bin/bash
cd /opt/sim-analytics
docker-compose -f docker-compose.prod.yml stop frontend
certbot renew --quiet
cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem ./nginx/ssl/
cp /etc/letsencrypt/live/yourdomain.com/privkey.pem ./nginx/ssl/
chown $USER:$USER ./nginx/ssl/*
docker-compose -f docker-compose.prod.yml up -d frontend
EOF

sudo chmod +x /opt/sim-analytics/renew-ssl.sh

# Add to crontab
echo "0 2 * * 0 /opt/sim-analytics/renew-ssl.sh" | sudo crontab -
```

## Monitoring and Maintenance

### 1. Log Management

```bash
# View logs
docker-compose -f docker-compose.prod.yml logs -f backend
docker-compose -f docker-compose.prod.yml logs -f frontend

# Log rotation setup
sudo tee /etc/logrotate.d/sim-analytics << 'EOF'
/opt/sim-analytics/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 root root
    postrotate
        docker kill -s USR1 $(docker-compose -f /opt/sim-analytics/docker-compose.prod.yml ps -q backend)
    endscript
}
EOF
```

### 2. Backup Strategy

```bash
# Create backup script
sudo tee /opt/sim-analytics/backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/opt/backups/sim-analytics"

mkdir -p $BACKUP_DIR

# Database backup
docker-compose -f /opt/sim-analytics/docker-compose.prod.yml exec -T db pg_dump -U sim_analytics_user sim_analytics_prod > $BACKUP_DIR/db_$DATE.sql

# File uploads backup
tar -czf $BACKUP_DIR/uploads_$DATE.tar.gz -C /opt/sim-analytics upload_data/

# Configuration backup
tar -czf $BACKUP_DIR/config_$DATE.tar.gz -C /opt/sim-analytics .env.production nginx/

# Cleanup old backups (keep 30 days)
find $BACKUP_DIR -name "*.sql" -o -name "*.tar.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
EOF

sudo chmod +x /opt/sim-analytics/backup.sh

# Schedule daily backups
echo "0 3 * * * /opt/sim-analytics/backup.sh" | sudo crontab -
```

### 3. Health Monitoring

```bash
# Create health check script
sudo tee /opt/sim-analytics/health-check.sh << 'EOF'
#!/bin/bash
cd /opt/sim-analytics

# Check all services are running
if ! docker-compose -f docker-compose.prod.yml ps | grep -q "Up"; then
    echo "ERROR: Some services are down"
    exit 1
fi

# Check application health endpoints
if ! curl -f http://localhost/health > /dev/null 2>&1; then
    echo "ERROR: Frontend health check failed"
    exit 1
fi

if ! curl -f http://localhost/api/health > /dev/null 2>&1; then
    echo "ERROR: Backend health check failed"
    exit 1
fi

echo "All health checks passed"
EOF

sudo chmod +x /opt/sim-analytics/health-check.sh

# Schedule health checks every 5 minutes
echo "*/5 * * * * /opt/sim-analytics/health-check.sh" | sudo crontab -
```

## Security Considerations

### 1. Firewall Configuration

```bash
# Configure UFW firewall
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow http
sudo ufw allow https
sudo ufw enable
```

### 2. Security Updates

```bash
# Enable automatic security updates
sudo apt install unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
```

### 3. Database Security

- Use strong passwords for all database users
- Regularly update PostgreSQL to latest version
- Configure database connection limits
- Enable database audit logging if required

## Scaling Considerations

### 1. Horizontal Scaling

For high-traffic deployments:

```yaml
# Add to docker-compose.prod.yml
backend:
  deploy:
    replicas: 3
  # ... other configuration

# Load balancer configuration in nginx
upstream backend {
    server backend_1:8000;
    server backend_2:8000;
    server backend_3:8000;
}
```

### 2. Database Optimization

- Configure PostgreSQL for production workloads
- Set up read replicas if needed
- Implement database connection pooling
- Regular VACUUM and ANALYZE operations

### 3. Caching Strategy

- Configure Redis for session storage and caching
- Implement application-level caching
- Use CDN for static assets
- Enable browser caching

## Troubleshooting

### Common Issues

1. **Service won't start**: Check logs and environment variables
2. **Database connection issues**: Verify credentials and network connectivity
3. **SSL certificate issues**: Check certificate validity and file permissions
4. **High memory usage**: Monitor and tune application settings
5. **Slow performance**: Check database queries and caching

### Emergency Procedures

```bash
# Quick restart all services
docker-compose -f docker-compose.prod.yml restart

# Restore from backup
docker-compose -f docker-compose.prod.yml stop
# Restore database from backup
# Restore files from backup
docker-compose -f docker-compose.prod.yml up -d

# Scale down during maintenance
docker-compose -f docker-compose.prod.yml scale backend=1

# Emergency shutdown
docker-compose -f docker-compose.prod.yml down
```

## Performance Tuning

### Database Configuration

Add to PostgreSQL configuration:

```sql
-- Optimize for production workload
ALTER SYSTEM SET shared_buffers = '256MB';
ALTER SYSTEM SET effective_cache_size = '1GB';
ALTER SYSTEM SET maintenance_work_mem = '64MB';
ALTER SYSTEM SET checkpoint_completion_target = 0.7;
ALTER SYSTEM SET wal_buffers = '16MB';
ALTER SYSTEM SET default_statistics_target = 100;
SELECT pg_reload_conf();
```

### Application Configuration

- Configure appropriate worker processes
- Set up connection pooling
- Enable query optimization
- Implement proper indexing strategy

This deployment guide provides a comprehensive production setup for the SIM Analytics Platform with security, monitoring, and maintenance considerations.
