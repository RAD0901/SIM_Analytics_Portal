# SIM Analytics Platform - Production Deployment Guide

## 🎯 Production Deployment Checklist

### 1. Pre-Deployment Requirements

#### Server Requirements
- **OS**: Ubuntu 20.04+ or CentOS 8+ 
- **CPU**: 4+ cores
- **RAM**: 8GB+ (16GB recommended)
- **Storage**: 100GB+ SSD
- **Network**: Public IP with ports 80, 443 open

#### Software Requirements
- Docker 20.10+
- Docker Compose 2.0+
- Nginx (if not using Docker nginx)
- SSL Certificate (Let's Encrypt recommended)

### 2. Environment Configuration

#### Create Production Environment File
```bash
# Copy template and customize
cp .env.docker .env.production

# Edit production values
nano .env.production
```

#### Required Production Changes
```env
# Database - Use strong passwords
POSTGRES_PASSWORD=your_strong_database_password_here
REDIS_PASSWORD=your_strong_redis_password_here

# Security - CRITICAL: Change these!
SECRET_KEY=your_super_secret_32_character_key_minimum_length_here
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=1

# Environment
ENVIRONMENT=production
DEBUG=false

# CORS - Set your actual domain
ALLOWED_ORIGINS=https://yourdomain.com

# Frontend
VITE_API_BASE_URL=https://api.yourdomain.com/api/v1
VITE_ENVIRONMENT=production
VITE_ENABLE_DEV_TOOLS=false
```

### 3. SSL Certificate Setup

#### Using Let's Encrypt (Recommended)
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d yourdomain.com -d api.yourdomain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### 4. Production Docker Compose

#### Create Production Override
```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  postgres:
    restart: always
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backups:/backups
    
  redis:
    restart: always
    command: redis-server --appendonly yes --requirepass ${REDIS_PASSWORD}
    
  backend:
    restart: always
    environment:
      - ENVIRONMENT=production
      - DEBUG=false
    volumes:
      - uploads_data:/app/uploads
      - ./logs:/app/logs
    
  frontend-prod:
    restart: always
    profiles: []  # Remove profile to enable by default
    
  # Disable development frontend
  frontend:
    profiles:
      - development

volumes:
  postgres_data:
    driver: local
  uploads_data:
    driver: local
```

### 5. Deployment Commands

#### Initial Deployment
```bash
# 1. Clone repository
git clone <your-repo-url>
cd sim-analytics-platform

# 2. Set up environment
cp .env.docker .env
# Edit .env with production values

# 3. Build and deploy
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# 4. Run migrations
docker-compose exec backend python -m alembic upgrade head

# 5. Create admin user
docker-compose exec backend python scripts/create_admin.py
```

#### Updates/Redeployment
```bash
# 1. Pull latest code
git pull origin main

# 2. Rebuild and restart
docker-compose -f docker-compose.yml -f docker-compose.prod.yml build
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# 3. Run any new migrations
docker-compose exec backend python -m alembic upgrade head
```

### 6. Backup Strategy

#### Database Backups
```bash
# Create backup script
cat > backup-db.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/path/to/backups"
DATE=$(date +%Y%m%d_%H%M%S)
docker-compose exec -T postgres pg_dump -U sim_user sim_analytics > "$BACKUP_DIR/sim_analytics_$DATE.sql"
find "$BACKUP_DIR" -name "*.sql" -mtime +7 -delete
EOF

chmod +x backup-db.sh

# Add to crontab
crontab -e
# Add: 0 2 * * * /path/to/backup-db.sh
```

#### File Backups
```bash
# Backup uploads and configuration
tar -czf backup_$(date +%Y%m%d).tar.gz uploads/ .env docker-compose*.yml
```

### 7. Monitoring Setup

#### Health Checks
```bash
# Check service status
docker-compose ps

# Check logs
docker-compose logs -f backend
docker-compose logs -f frontend-prod

# Health endpoints
curl http://localhost:8000/health
curl http://localhost/health
```

#### Log Management
```bash
# Configure log rotation
sudo nano /etc/logrotate.d/docker-compose

# Add:
/var/lib/docker/containers/*/*.log {
    rotate 7
    daily
    compress
    size=1M
    missingok
    delaycompress
    copytruncate
}
```

### 8. Security Hardening

#### Firewall Configuration
```bash
# UFW firewall
sudo ufw enable
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw deny 5432/tcp   # Block direct DB access
sudo ufw deny 6379/tcp   # Block direct Redis access
```

#### Docker Security
```bash
# Run with non-root user
# Already configured in Dockerfiles

# Limit resources
# Add to docker-compose.yml:
services:
  backend:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 2G
```

### 9. Performance Optimization

#### Database Optimization
```sql
-- Add to postgres initialization
-- Optimize for your server specs
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 4MB
maintenance_work_mem = 64MB
```

#### Nginx Optimization
```nginx
# Add to nginx.conf
worker_processes auto;
worker_connections 1024;

gzip on;
gzip_types text/plain text/css application/json application/javascript;

client_max_body_size 50M;
```

### 10. Troubleshooting

#### Common Issues
```bash
# 1. Database connection issues
docker-compose logs postgres
docker-compose exec postgres psql -U sim_user -d sim_analytics

# 2. Frontend build issues
docker-compose exec frontend-prod nginx -t
docker-compose logs frontend-prod

# 3. Backend API issues
docker-compose exec backend python -c "from app.database import engine; print('DB OK')"
docker-compose logs backend

# 4. Permission issues
sudo chown -R 1000:1000 uploads/
sudo chmod -R 755 uploads/
```

#### Performance Issues
```bash
# Check resource usage
docker stats

# Check database performance
docker-compose exec postgres psql -U sim_user -d sim_analytics -c "SELECT * FROM pg_stat_activity;"

# Check disk space
df -h
docker system df
```

### 11. Maintenance Tasks

#### Regular Maintenance
```bash
# Weekly cleanup
docker system prune -f
docker volume prune -f

# Update dependencies (monthly)
docker-compose pull
docker-compose build --no-cache

# Database maintenance
docker-compose exec postgres psql -U sim_user -d sim_analytics -c "VACUUM ANALYZE;"
```

## 🎉 Production Deployment Complete!

Your SIM Analytics Platform is now running in production with:
- ✅ Secure HTTPS encryption
- ✅ Automated backups
- ✅ Health monitoring
- ✅ Performance optimization
- ✅ Security hardening

**Next Steps:**
1. Monitor logs and performance for first 24 hours
2. Test all functionality with real data
3. Set up monitoring alerts
4. Train users on the platform
5. Plan regular maintenance schedule
