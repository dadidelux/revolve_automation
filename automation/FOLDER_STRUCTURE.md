# Automation Folder Structure

## Root: `python_programs/automation/`

All paths are relative to `python_programs/automation/` as the root folder.

### 📁 Main Files
```
python_programs/automation/
├── selenium_clock_automation.py    ← Main automation script
├── config.py                       ← Configuration (no hardcoded credentials)
├── requirements.txt                ← Dependencies
├── env.example                     ← Environment variables template
├── .gitignore                      ← Git ignore rules
└── README.md                       ← Project documentation
```

### 📁 Logs
```
python_programs/automation/
└── automation/
    └── clock_automation.log       ← Main log file (gitignored)
```

### 📁 Screenshots
```
python_programs/automation/
└── automation/
    └── screenshots/
        └── YYYY-MM-DD/            ← Date-based folders (gitignored)
            ├── login_page.png
            ├── dashboard.png
            ├── dropdown_open_*.png
            ├── confirmation_modal_*.png
            └── final_*.png
```

### 📁 Utilities
```
python_programs/automation/
└── utils/
    ├── __init__.py
    ├── time_utils.py              ← Time management
    ├── web_utils.py               ← Web automation
    ├── logging_utils.py           ← Logging
    └── slack_utils.py             ← Slack integration
```

### 📁 Documentation
```
python_programs/automation/
├── FOLDER_STRUCTURE.md            ← This file
├── selenium_automation_plan.md    ← Automation planning document
└── config.example.py              ← Example configuration
```

## 🔧 Path Configuration

### Log File
- **Config**: `LOG_FILE = "automation/clock_automation.log"`
- **Creates**: `python_programs/automation/automation/clock_automation.log`
- **Git Status**: ❌ Ignored (contains sensitive logs)

### Screenshots
- **Main Script**: `automation/screenshots/{date}/`
- **Creates**: `python_programs/automation/automation/screenshots/YYYY-MM-DD/`
- **Git Status**: ❌ Ignored (contains personal work data)

## 💡 Why This Structure?

1. **Production Ready**: Only essential files for automation
2. **Security**: No hardcoded credentials or sensitive data
3. **Clean**: Removed all test and debug files
4. **Organized**: Logs and screenshots in dedicated subfolder
5. **Git Safe**: Sensitive files properly ignored

## 🚀 Running the Automation

From `python_programs/automation/`:
```bash
# Main automation
python selenium_clock_automation.py
```

## 🔒 Security Features

- ✅ **No hardcoded credentials** in config.py
- ✅ **Environment variables** for sensitive data
- ✅ **Screenshots gitignored** (contain personal work data)
- ✅ **Logs gitignored** (contain execution details)
- ✅ **Config.example.py** for reference (no real credentials)
