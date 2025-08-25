# Revolve HR Hub Clock In/Out Automation

This project automates clock in/out operations for the Revolve HR Hub system based on Philippine Time (PHT) schedule.

## Features

- **Automated Clock Operations**: Automatically clocks in/out at scheduled times
- **Philippine Time Support**: Handles PHT timezone and schedule
- **Robust Error Handling**: Retry logic and fallback mechanisms
- **Comprehensive Logging**: Detailed operation logs and monitoring
- **Slack Integration**: Real-time notifications and screenshot sharing
- **Headless Browser Support**: Can run without GUI for server deployment

## Schedule

- **7:00 AM**: Clock In (Morning start)
- **12:00 PM**: Clock Out (Lunch break)
- **1:00 PM**: Clock In (Return from lunch)
- **6:00 PM**: Clock Out (End of workday)

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configuration Setup

**SECURITY**: The `config.py` file no longer contains hardcoded credentials and is safe to commit.

1. Copy the environment variables template:
   ```bash
   cp env.example .env
   ```

2. Edit `.env` with your actual credentials:
   - `REVOLVE_USERNAME`: Your Revolve HR Hub email
   - `REVOLVE_PASSWORD`: Your Revolve HR Hub password
   - `SLACK_BOT_TOKEN`: Your Slack bot token (optional)

### 3. Environment Variables

The `.env` file contains all your sensitive configuration. See `env.example` for a complete template:

```bash
# Required: Revolve HR Hub Credentials
REVOLVE_USERNAME=your_email@revolve.com
REVOLVE_PASSWORD=your_password_here

# Optional: Slack Integration
SLACK_BOT_TOKEN=xoxb-your-slack-bot-token-here
SLACK_CHANNEL=#revolve-attendance
SLACK_CHANNEL_AUTOMATION=#revolve-attendance

# Optional: Browser Settings
HEADLESS=false  # Set to true for headless mode
LOG_LEVEL=INFO
```

### 4. Test the Setup

Run the automation manually first to ensure everything works:

```bash
python selenium_clock_automation.py
```

## Usage

### Manual Execution

```bash
python selenium_clock_automation.py
```

### Automated Execution (Cron)

Set up a cron job to run every 15 minutes:

```bash
# Edit crontab
crontab -e

# Add this line (adjust path as needed)
*/15 * * * * cd /path/to/automation && python selenium_clock_automation.py
```

## Project Structure

```
automation/
├── selenium_clock_automation.py  # Main automation script
├── config.py                     # Configuration (contains credentials)
├── config.example.py             # Example configuration
├── .env                          # Environment variables (contains credentials)
├── env.example                   # Example environment variables
├── requirements.txt              # Python dependencies
├── utils/                        # Utility modules
│   ├── time_utils.py            # Time management
│   ├── web_utils.py             # Web automation
│   ├── logging_utils.py         # Logging utilities
│   └── slack_utils.py           # Slack notifications and screenshots
├── screenshots/                  # Screenshots organized by date
│   ├── README.md                 # Screenshot organization guide
│   ├── 2025-08-22/              # Screenshots from specific dates
│   └── ...                      # More date folders
└── README.md                     # This file
```

## Security Notes

- **Never commit** `config.py` or `.env` files to version control
- Use environment variables for sensitive information
- The automation logs all actions for audit purposes
- Consider using encrypted configuration files for production

## Troubleshooting

### Common Issues

1. **ChromeDriver not found**: The script automatically downloads ChromeDriver
2. **Login failures**: Check credentials and network connectivity
3. **Element not found**: Website structure may have changed
4. **Timezone issues**: Ensure system timezone is correct

### Logs

Check the log file (`clock_automation.log`) for detailed information about operations and errors.

## Slack Integration

The automation can send real-time notifications and screenshots to Slack:

### Setup
1. Create a Slack app and get your bot token
2. Add the bot to the `#revolve-attendance` channel
3. Set environment variables:
   ```bash
   SLACK_BOT_TOKEN=xoxb-your-bot-token
   SLACK_CHANNEL=#revolve-attendance
   SLACK_CHANNEL_AUTOMATION=#revolve-attendance
   ```

### Notifications Sent
- **Action Start**: When automation begins
- **Success/Failure**: Operation completion status
- **Screenshots**: All captured screenshots uploaded to Slack
- **Error Alerts**: Detailed error notifications
- **Schedule Updates**: Next action timing information

### Benefits
- **Real-time Monitoring**: Get instant updates on automation status
- **Visual Verification**: See screenshots of each step
- **Team Collaboration**: Share automation results with your team
- **Error Tracking**: Immediate notification of any issues

### Screenshot Organization
- **Date-based Folders**: Screenshots are automatically organized by date (YYYY-MM-DD)
- **Step-by-step Capture**: Each automation step is documented with screenshots
- **Easy Navigation**: Find screenshots from specific dates quickly
- **Historical Records**: Maintain a complete audit trail of all automation runs

## Monitoring

The automation provides comprehensive logging including:
- Operation start/completion
- Success/failure status
- Performance metrics
- Error details with context
- Security events
- Slack notifications and screenshots

## Support

For issues or questions:
1. Check the logs first
2. Verify configuration settings
3. Test manually before automated execution
4. Ensure all dependencies are installed

## License

This project is for internal use only. Please ensure compliance with your organization's policies regarding automated access to HR systems.
