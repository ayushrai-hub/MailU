# MailU Deployment Guide

## Overview

This guide covers deploying MailU to production environments. MailU supports multiple deployment options including Docker, cloud platforms, and traditional server deployments.

## Prerequisites

- Python 3.10+ or Docker
- Google Cloud account with Gmail API enabled
- OAuth 2.0 credentials configured
- Ollama (optional, for local LLM)

## Deployment Options

### 1. Docker Deployment

#### Build Docker Image

```bash
# Build image
docker build -t mailu:latest .

# Tag for registry
docker tag mailu:latest your-registry/mailu:latest

# Push to registry (if using remote registry)
docker push your-registry/mailu:latest
```

#### Run Docker Container

```bash
# Run container with environment variables
docker run -d \
  --name mailu \
  -p 8080:8080 \
  -p 8501:8501 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/token.json.enc:/app/token.json.enc \
  -e GOOGLE_CLIENT_ID="your_client_id" \
  -e GOOGLE_CLIENT_SECRET="your_client_secret" \
  -e GOOGLE_REDIRECT_URI="http://localhost:8080/callback" \
  -e DATABASE_URL="sqlite:///./data/mailu.db" \
  -e CHROMA_PERSIST_DIR="./data/chroma_data" \
  mailu:latest
```

#### Using Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  mailu:
    build: .
    ports:
      - "8080:8080"
      - "8501:8501"
    volumes:
      - ./data:/app/data
      - ./token.json.enc:/app/token.json.enc
    environment:
      - GOOGLE_CLIENT_ID=${GOOGLE_CLIENT_ID}
      - GOOGLE_CLIENT_SECRET=${GOOGLE_CLIENT_SECRET}
      - GOOGLE_REDIRECT_URI=${GOOGLE_REDIRECT_URI}
      - DATABASE_URL=sqlite:///./data/mailu.db
      - CHROMA_PERSIST_DIR=./data/chroma_data
      - OLLAMA_BASE_URL=${OLLAMA_BASE_URL:-http://localhost:11434}
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    restart: unless-stopped
```

Run with:
```bash
docker-compose up -d
```

### 2. Cloud Platform Deployment

#### Render

1. Connect your repository to Render
2. Create new Web Service
3. Configure:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python backend/main.py`
   - **Environment Variables**: Add all required env vars
4. Deploy

#### Railway

1. Connect repository to Railway
2. Create new project
3. Add environment variables
4. Deploy

#### Heroku

1. Create Heroku app:
   ```bash
   heroku create mailu-app
   ```

2. Set environment variables:
   ```bash
   heroku config:set GOOGLE_CLIENT_ID="your_client_id"
   heroku config:set GOOGLE_CLIENT_SECRET="your_client_secret"
   # ... other variables
   ```

3. Deploy:
   ```bash
   git push heroku main
   ```

### 3. Traditional Server Deployment

#### Installation

```bash
# Clone repository
git clone <repository-url>
cd MailU

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export GOOGLE_CLIENT_ID="your_client_id"
export GOOGLE_CLIENT_SECRET="your_client_secret"
export DATABASE_URL="sqlite:///./data/mailu.db"
# ... other variables
```

#### Run with systemd

Create `/etc/systemd/system/mailu.service`:

```ini
[Unit]
Description=MailU Email Intelligence System
After=network.target

[Service]
Type=simple
User=mailu
WorkingDirectory=/opt/mailu
Environment="PATH=/opt/mailu/venv/bin"
ExecStart=/opt/mailu/venv/bin/python backend/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable mailu
sudo systemctl start mailu
```

## Environment Variables

Required environment variables:

```bash
# Gmail API
GOOGLE_CLIENT_ID=your_client_id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8080/callback

# Database
DATABASE_URL=sqlite:///./data/mailu.db

# Vector Database
CHROMA_PERSIST_DIR=./data/chroma_data

# LLM (Optional)
OLLAMA_BASE_URL=http://localhost:11434

# Logging
LOG_LEVEL=INFO
```

## Health Checks

### Manual Health Check

```bash
# Using health check script
python scripts/deployment/health_check.py

# Using curl
curl http://localhost:8080/health
```

### Automated Monitoring

Set up monitoring to check `/health` endpoint regularly:
- **Interval**: Every 30 seconds
- **Timeout**: 10 seconds
- **Failure Threshold**: 3 consecutive failures

## Backups

### Manual Backup

```bash
# Run backup script
./scripts/deployment/backup_database.sh
```

### Automated Backups

#### Cron Job

Add to crontab (`crontab -e`):

```bash
# Daily backup at 2 AM
0 2 * * * /path/to/mailu/scripts/deployment/backup_database.sh >> /var/log/mailu-backup.log 2>&1
```

#### Docker Backup

```bash
# Backup from running container
docker exec mailu /app/scripts/deployment/backup_database.sh
```

### Backup Retention

Backups are automatically cleaned up after 7 days. Configure retention in `backup_database.sh`:

```bash
RETENTION_DAYS=7  # Adjust as needed
```

## Monitoring

### Logs

#### Docker Logs
```bash
docker logs mailu
docker logs -f mailu  # Follow logs
```

#### Application Logs
Logs are stored in `logs/` directory by default.

### Metrics

Monitor the following:
- API response times
- Database query performance
- Memory usage
- Disk space
- Error rates

## Scaling

### Horizontal Scaling

MailU is stateless and can be scaled horizontally:
1. Deploy multiple instances
2. Use load balancer (nginx, HAProxy)
3. Share database and ChromaDB via shared storage

### Vertical Scaling

Increase resources for single instance:
- **CPU**: For embedding generation and LLM inference
- **Memory**: For ChromaDB and embeddings
- **Disk**: For database and vector storage

## Security Considerations

### Production Checklist

- [ ] Use encrypted OAuth tokens
- [ ] Enable HTTPS/TLS
- [ ] Set secure environment variables
- [ ] Restrict database access
- [ ] Enable rate limiting
- [ ] Set up firewall rules
- [ ] Regular security updates
- [ ] Monitor for security issues

### OAuth Token Security

```bash
# Encrypt token before deployment
python scripts/auth/encrypt_existing_token.py
```

## Troubleshooting

### Common Issues

#### Container Won't Start

Check logs:
```bash
docker logs mailu
```

Verify environment variables:
```bash
docker exec mailu env | grep GOOGLE
```

#### Database Connection Issues

Verify database path:
```bash
docker exec mailu ls -la /app/data/
```

Check permissions:
```bash
docker exec mailu chmod 755 /app/data
```

#### Health Check Failing

Check API endpoint:
```bash
curl http://localhost:8080/health
```

Verify service is running:
```bash
docker exec mailu ps aux | grep python
```

## Rollback Strategy

### Docker Rollback

```bash
# Tag previous working image
docker tag mailu:previous mailu:latest

# Restart container
docker-compose restart
```

### Database Rollback

```bash
# Restore from backup
gunzip data/backups/mailu_db_YYYYMMDD_HHMMSS.db.gz
cp data/backups/mailu_db_YYYYMMDD_HHMMSS.db data/mailu.db
```

## Performance Optimization

### Database Optimization

- Enable indexes on frequently queried columns
- Regular database maintenance (VACUUM for SQLite)
- Connection pooling

### ChromaDB Optimization

- Persistent storage on fast disks (SSD)
- Adequate memory allocation
- Batch embedding operations

### API Optimization

- Enable response caching
- Use async operations where possible
- Implement rate limiting

## Support

For deployment issues:
- Check logs: `logs/` directory
- Review documentation: `Docs/` directory
- Run health checks: `scripts/deployment/health_check.py`

---

**Last Updated**: January 17, 2025
**Version**: 1.0.0
