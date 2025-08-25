FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    unzip \
    curl \
    cron \
    xvfb \
    xauth \
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libxcomposite1 \
    libxdamage1 \
    libxrandr2 \
    libgbm1 \
    libxss1 \
    libnss3 \
    && rm -rf /var/lib/apt/lists/*

# Install Google Chrome and ChromeDriver
RUN wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /usr/share/keyrings/google-chrome-keyring.gpg \
    && echo "deb [arch=amd64 signed-by=/usr/share/keyrings/google-chrome-keyring.gpg] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update \
    && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

# Install ChromeDriver
RUN CHROME_DRIVER_VERSION=$(curl -sS chromedriver.storage.googleapis.com/LATEST_RELEASE) \
    && wget -O /tmp/chromedriver.zip http://chromedriver.storage.googleapis.com/$CHROME_DRIVER_VERSION/chromedriver_linux64.zip \
    && unzip /tmp/chromedriver.zip chromedriver -d /usr/bin/ \
    && rm /tmp/chromedriver.zip \
    && chmod +x /usr/bin/chromedriver

# Set up timezone
ENV TZ=Asia/Manila
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# Set up working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/automation/screenshots /app/logs

# Set environment variables for headless Chrome
ENV DISPLAY=:99
ENV CHROME_BIN=/usr/bin/google-chrome
ENV CHROME_PATH=/usr/bin/google-chrome

# Create entrypoint script
RUN echo '#!/bin/bash\n\
# Start virtual display\n\
Xvfb :99 -screen 0 1920x1080x24 &\n\
\n\
# Create cron jobs\n\
cat > /tmp/crontab << EOF\n\
0 7 * * 2-6 cd /app && /usr/local/bin/python selenium_clock_automation.py >> /app/logs/cron.log 2>&1\n\
0 12 * * 2-6 cd /app && /usr/local/bin/python selenium_clock_automation.py >> /app/logs/cron.log 2>&1\n\
0 13 * * 2-6 cd /app && /usr/local/bin/python selenium_clock_automation.py >> /app/logs/cron.log 2>&1\n\
0 18 * * 2-6 cd /app && /usr/local/bin/python selenium_clock_automation.py >> /app/logs/cron.log 2>&1\n\
EOF\n\
crontab /tmp/crontab\n\
\n\
# Start cron daemon in foreground\n\
cron -f' > /app/entrypoint.sh

RUN chmod +x /app/entrypoint.sh

# Create volume mount points
VOLUME ["/app/automation/screenshots", "/app/logs"]

# Expose any ports if needed (not required for this automation)

# Set the entrypoint
ENTRYPOINT ["/app/entrypoint.sh"]