# Docker Deployment Guide for Revolve HR Hub Automation

## Overview
This guide explains how to deploy the Revolve HR Hub clock automation system in a Docker container on a VPS server with automatic scheduling.

## Prerequisites
- VPS with Docker and Docker Compose installed
- Network access to revolve.hrhub.ph
- Valid Revolve credentials
- Slack bot token (optional, for notifications)

## Files Included
- `Dockerfile` - Container configuration
- `docker-compose.yml` - Docker Compose setup
- `crontab` - Cron schedule configuration
- `.env` - Environment variables (create this)

## Setup Instructions

### 1. Create Environment File
Create a `.env` file with your credentials:

```bash
# Revolve HR Hub credentials
REVOLVE_USERNAME=your_username_here
REVOLVE_PASSWORD=your_password_here

# Slack notifications (optional)
SLACK_BOT_TOKEN=xoxb-your-slack-bot-token
SLACK_CHANNEL=#revolve-attendance

# Logging
LOG_LEVEL=INFO
```

### 2. Upload Files to VPS
Upload the entire automation folder to your VPS:
```bash
scp -r automation/ user@your-vps-ip:/opt/revolve-automation/
```

### 3. Build and Push to Docker Hub (Local Machine)

First, build and push the image from your local machine:

```bash
# On Windows
build-and-push.bat your-dockerhub-username v1.0

# On Linux/Mac  
chmod +x build-and-push.sh
./build-and-push.sh your-dockerhub-username v1.0
```

### 4. Deploy on VPS
Update `docker-compose.yml` with your Docker Hub username:
```yaml
image: your-dockerhub-username/revolve-automation:latest
```

SSH into your VPS and deploy:
```bash
cd /opt/revolve-automation
docker-compose pull
docker-compose up -d
```

## Schedule Configuration

The automation runs at these Philippine Time (PHT) hours:
- **7:00 AM** - Morning clock in
- **12:00 PM** - Lunch break clock out  
- **1:00 PM** - Afternoon clock in
- **6:00 PM** - End of day clock out

**Days**: Tuesday to Saturday only

## Container Management

### View Logs
```bash
# Real-time logs
docker-compose logs -f revolve-automation

# Cron logs specifically
docker exec revolve-clock-automation tail -f /app/logs/cron.log
```

### Restart Container
```bash
docker-compose restart revolve-automation
```

### Stop Container
```bash
docker-compose down
```

### Update Container
```bash
# Pull latest image from Docker Hub
docker-compose pull
docker-compose up -d

# Or specific version
docker-compose down
# Update image tag in docker-compose.yml
docker-compose up -d
```

### Build New Version Locally
```bash
# Build and push new version
./build-and-push.sh your-dockerhub-username v1.1

# Update docker-compose.yml on VPS with new version tag
# Then: docker-compose pull && docker-compose up -d
```

## File Persistence

The following directories are mounted as volumes:
- `./automation/screenshots` - Automation screenshots
- `./logs` - Application and cron logs

## Troubleshooting

### Container Won't Start
1. Check Docker logs: `docker-compose logs revolve-automation`
2. Verify `.env` file exists and has correct credentials
3. Ensure VPS has internet access

### Automation Not Running
1. Check if cron is running: `docker exec revolve-clock-automation pgrep cron`
2. View cron logs: `docker exec revolve-clock-automation tail -f /app/logs/cron.log`
3. Manually test: `docker exec revolve-clock-automation python /app/selenium_clock_automation.py`

### Chrome/WebDriver Issues
1. Container includes Chrome and ChromeDriver
2. Runs in headless mode by default
3. Check logs for WebDriver errors

### Time Zone Issues
1. Container is configured for Asia/Manila timezone
2. Verify with: `docker exec revolve-clock-automation date`

## Security Considerations

1. **Credentials**: Store in `.env` file, never commit to git
2. **VPS Access**: Use SSH keys, disable password authentication
3. **Firewall**: Only expose necessary ports
4. **Updates**: Keep Docker and system packages updated

## Monitoring

### Health Checks
The container includes health checks for the cron daemon:
```bash
docker inspect --format='{{.State.Health.Status}}' revolve-clock-automation
```

### Resource Usage
```bash
docker stats revolve-clock-automation
```

## Backup

### Backup Screenshots and Logs
```bash
tar -czf backup-$(date +%Y%m%d).tar.gz automation/screenshots logs/
```

### Restore
```bash
tar -xzf backup-YYYYMMDD.tar.gz
```

## Performance Notes

- Container memory usage: ~200-300MB
- CPU usage: Low (only during execution)
- Network: Minimal (HTTPS requests only)
- Storage: Screenshots accumulate over time

## Support

For issues:
1. Check container logs
2. Verify network connectivity to revolve.hrhub.ph  
3. Test credentials manually
4. Check VPS system resources