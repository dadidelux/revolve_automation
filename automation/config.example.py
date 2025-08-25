"""
Configuration file for Revolve HR Hub Clock In/Out Automation
Copy this file to config.py and fill in your actual credentials
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    # URLs
    BASE_URL = "https://revolve.hrhub.ph/"
    DASHBOARD_URL = "https://revolve.hrhub.ph/EmployeeDashboard.aspx"
    
    # Credentials (should be in .env file)
    # Replace these with your actual credentials
    USERNAME = os.getenv("REVOLVE_USERNAME", "your_email@revolve.com")
    PASSWORD = os.getenv("REVOLVE_PASSWORD", "your_password_here")
    
    # Time Schedule (Philippine Time - PHT)
    CLOCK_IN_MORNING = "07:00"
    CLOCK_OUT_LUNCH = "12:00"
    CLOCK_IN_AFTERNOON = "13:00"
    CLOCK_OUT_EVENING = "18:00"
    
    # Timezone
    TIMEZONE = "Asia/Manila"
    
    # Browser Settings
    HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
    BROWSER_TIMEOUT = 30
    IMPLICIT_WAIT = 10
    
    # Retry Settings
    MAX_RETRIES = 3
    RETRY_DELAY = 5
    
    # Logging
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = "clock_automation.log"
    
    # Selectors
    SELECTORS = {
        "username_input": "input[name='username'], input[type='email'], #username",
        "password_input": "input[name='password'], input[type='password'], #password",
        "login_button": "button[type='submit'], input[type='submit'], .login-btn",
        "clock_dropdown": ".clock-in-out-dropdown",
        "clock_in_button": "[data-bind*='webBundyLogIn']",
        "clock_out_button": "[data-bind*='webBundyLogOut']",
        "dropdown_toggle": ".dropdown-toggle",
        "dropdown_menu": ".dropdown-menu"
    }
    
    # Wait times
    WAIT_TIMES = {
        "page_load": 10,
        "element_visible": 15,
        "element_clickable": 10,
        "action_completion": 5
    }
