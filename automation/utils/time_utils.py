"""
Time utilities for Philippine Time (PHT) handling and schedule management
"""
import datetime
import pytz
from typing import Optional, Tuple
from config import Config

class TimeManager:
    def __init__(self):
        self.pht_timezone = pytz.timezone(Config.TIMEZONE)
    
    def get_current_pht_time(self) -> datetime.datetime:
        """Get current time in Philippine Time (PHT)"""
        utc_now = datetime.datetime.utcnow()
        utc_now = pytz.utc.localize(utc_now)
        pht_now = utc_now.astimezone(self.pht_timezone)
        return pht_now
    
    def get_current_pht_time_string(self) -> str:
        """Get current PHT time as formatted string"""
        current_time = self.get_current_pht_time()
        return current_time.strftime("%H:%M")
    
    def get_current_pht_date(self) -> str:
        """Get current PHT date as formatted string"""
        current_time = self.get_current_pht_time()
        return current_time.strftime("%Y-%m-%d")
    
    def is_workday(self) -> bool:
        """Check if current day is a workday (Monday-Friday)"""
        current_time = self.get_current_pht_time()
        return current_time.weekday() < 5  # 0=Monday, 4=Friday
    
    def determine_clock_action(self) -> Tuple[str, str]:
        """
        Determine what clock action should be performed based on current time
        
        Returns:
            Tuple of (action, reason) where action is 'clock_in', 'clock_out', or 'none'
        """
        current_time = self.get_current_pht_time()
        current_hour = current_time.hour
        current_minute = current_time.minute
        current_time_str = current_time.strftime("%H:%M")
        
        # Morning clock-in window: 7:00 AM - 9:00 AM
        if (current_hour == 7 and current_minute >= 0) or (current_hour == 8) or (current_hour == 9 and current_minute == 0):
            return 'clock_in', 'Morning shift window (7:00 AM - 9:00 AM)'
        
        # Morning clock-out window: 12:00 PM - 12:30 PM
        if (current_hour == 12 and current_minute >= 0 and current_minute <= 30):
            return 'clock_out', 'Morning shift end window (12:00 PM - 12:30 PM)'
        
        # Afternoon clock-in window: 12:30 PM - 2:00 PM
        if (current_hour == 12 and current_minute >= 30) or (current_hour == 13) or (current_hour == 14 and current_minute == 0):
            return 'clock_in', 'Afternoon shift window (12:30 PM - 2:00 PM)'
        
        # Afternoon clock-out window: 6:00 PM onwards
        if current_hour >= 18:  # 6:00 PM and later
            return 'clock_out', 'Afternoon shift end window (6:00 PM onwards)'
        
        return 'none', 'No scheduled action at this time'
    
    def get_next_action_time(self) -> Optional[Tuple[str, str]]:
        """
        Get the next scheduled action and its time
        
        Returns:
            Tuple of (action, time) or None if no more actions today
        """
        current_time = self.get_current_pht_time()
        current_hour = current_time.hour
        current_minute = current_time.minute
        
        # Define schedule with times
        schedule = [
            (Config.CLOCK_IN_MORNING, 'clock_in', 'Morning start'),
            (Config.CLOCK_OUT_LUNCH, 'clock_out', 'Lunch break'),
            (Config.CLOCK_IN_AFTERNOON, 'clock_in', 'Afternoon start'),
            (Config.CLOCK_OUT_EVENING, 'clock_out', 'End of day')
        ]
        
        for time_str, action, description in schedule:
            hour, minute = map(int, time_str.split(':'))
            schedule_time = current_time.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            if schedule_time > current_time:
                return action, time_str
        
        return None
    
    def should_execute_now(self, tolerance_minutes: int = 0) -> bool:
        """
        Check if we should execute the automation now based on schedule
        
        Args:
            tolerance_minutes: Not used (kept for compatibility)
            
        Returns:
            True if we should execute now
        """
        action, reason = self.determine_clock_action()
        # Execute if we're within any of the tolerance windows
        return action != 'none'
    
    def format_time_for_logging(self, dt: datetime.datetime) -> str:
        """Format datetime for logging purposes"""
        return dt.strftime("%Y-%m-%d %H:%M:%S %Z")
    
    def get_time_until_next_action(self) -> Optional[int]:
        """
        Get minutes until next scheduled action
        
        Returns:
            Minutes until next action or None if no more actions today
        """
        next_action = self.get_next_action_time()
        if not next_action:
            return None
        
        action, time_str = next_action
        hour, minute = map(int, time_str.split(':'))
        current_time = self.get_current_pht_time()
        next_time = current_time.replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        if next_time <= current_time:
            return 0
        
        time_diff = (next_time - current_time).total_seconds() / 60
        return int(time_diff)
