#!/usr/bin/env python3
"""
Main automation script for Revolve HR Hub Clock In/Out operations
"""
import time
import sys
import os
from datetime import datetime

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import Config
from utils.time_utils import TimeManager
from utils.web_utils import WebManager
from utils.logging_utils import LogManager
from utils.slack_utils import SlackNotifier

class ClockAutomation:
    def __init__(self):
        self.log_manager = LogManager()
        self.logger = self.log_manager.get_logger()
        self.time_manager = TimeManager()
        self.web_manager = None
        self.slack_notifier = SlackNotifier()
        self.screenshots_taken = []
        
        # Create screenshots directory with date-based subfolder
        from datetime import datetime
        today = datetime.now().strftime("%Y-%m-%d")
        self.screenshots_dir = f"automation/screenshots/{today}"
        os.makedirs(self.screenshots_dir, exist_ok=True)
        
    def run(self):
        """Main execution method"""
        start_time = time.time()
        
        try:
            self.logger.info("=" * 50)
            self.logger.info("Starting Revolve HR Hub Clock Automation")
            self.logger.info("=" * 50)
            
            # Check if we should execute now
            if not self.time_manager.should_execute_now():
                action, reason = self.time_manager.determine_clock_action()
                if action == 'none':
                    self.logger.info(f"No action needed: {reason}")
                    # Send Slack notification for no action needed
                    self.slack_notifier.send_notification(
                        f"No clock action needed at this time.\n**Reason:** {reason}",
                        "clock_automation_status"
                    )
                else:
                    next_action = self.time_manager.get_next_action_time()
                    if next_action:
                        action_name, action_time = next_action
                        time_until = self.time_manager.get_time_until_next_action()
                        self.logger.info(f"Next action: {action_name} at {action_time} (in {time_until} minutes)")
                        # Send Slack notification for next action
                        self.slack_notifier.send_notification(
                            f"Next clock action scheduled:\n**Action:** {action_name.replace('_', ' ').title()}\n**Time:** {action_time}\n**In:** {time_until} minutes",
                            "clock_automation_schedule"
                        )
                    else:
                        self.logger.info("No more actions scheduled for today")
                        self.slack_notifier.send_notification(
                            "No more clock actions scheduled for today.",
                            "clock_automation_schedule"
                        )
                return
            
            # Get current action
            action, reason = self.time_manager.determine_clock_action()
            self.logger.info(f"Executing action: {action} - {reason}")
            
            # Send Slack notification for action start
            self.slack_notifier.send_notification(
                f"🚀 Starting clock automation:\n**Action:** {action.replace('_', ' ').title()}\n**Reason:** {reason}",
                "clock_automation_start"
            )
            
            # Initialize web automation
            if not self._setup_web_automation():
                self.logger.error("Failed to setup web automation")
                # Send error notification to Slack
                self.slack_notifier.send_error_notification(
                    "Failed to setup web automation",
                    "web_automation_setup"
                )
                return
            
            # Perform the clock action
            success = self._perform_clock_action(action)
            
            # Log results
            duration = time.time() - start_time
            if success:
                self.logger.info(f"Clock automation completed successfully in {duration:.2f}s")
                self.log_manager.log_operation_success("Clock automation", f"Action: {action}")
                
                # Send success notification to Slack
                self.slack_notifier.send_notification(
                    f"✅ Clock automation completed successfully!\n**Action:** {action.replace('_', ' ').title()}\n**Duration:** {duration:.2f} seconds",
                    "clock_automation_success"
                )
                
                # Send automation summary with screenshots to Slack
                self.slack_notifier.send_automation_summary(
                    action, True, duration, self.screenshots_taken
                )
                
                # Send screenshots to Slack
                if self.screenshots_taken:
                    self.logger.info("Sending screenshots to Slack...")
                    for screenshot in self.screenshots_taken:
                        if os.path.exists(screenshot):
                            screenshot_name = os.path.basename(screenshot)
                            self.slack_notifier.send_screenshot(
                                screenshot, 
                                "clock_automation", 
                                screenshot_name.replace('.png', '').replace('_', ' ').title()
                            )
                            time.sleep(1)  # Small delay between uploads
            else:
                self.logger.error(f"Clock automation failed after {duration:.2f}s")
                self.log_manager.log_operation_failure("Clock automation", "Action failed", f"Action: {action}")
                
                # Send failure notification to Slack
                self.slack_notifier.send_error_notification(
                    f"Clock automation failed for action: {action}",
                    "clock_automation_failure"
                )
                
        except Exception as e:
            duration = time.time() - start_time
            self.logger.error(f"Clock automation crashed after {duration:.2f}s: {str(e)}")
            self.log_manager.log_error_with_context(e, "Main execution", "Clock automation")
            
            # Send crash notification to Slack
            self.slack_notifier.send_error_notification(
                f"Clock automation crashed: {str(e)}",
                "clock_automation_crash"
            )
            
        finally:
            # Keep browser open for a bit so user can see the results
            if self.web_manager:
                self.logger.info("Keeping browser open for 10 seconds so you can see the results...")
                time.sleep(10)
                
                # Cleanup
                self.web_manager.close_driver()
            
            self.logger.info("=" * 50)
            self.logger.info("Clock automation finished")
            self.logger.info("=" * 50)
    
    def _setup_web_automation(self) -> bool:
        """Setup web automation components"""
        try:
            self.log_manager.log_operation_start("Web automation setup")
            
            # Initialize web manager with visible browser (headless=False)
            self.web_manager = WebManager(headless=False)
            
            # Setup Chrome driver
            if not self.web_manager.setup_driver():
                self.logger.error("Failed to setup Chrome driver")
                return False
            
            # Navigate to login page
            if not self.web_manager.navigate_to_url(Config.BASE_URL):
                self.logger.error("Failed to navigate to login page")
                return False
            
            # Perform login
            if not self._login_to_system():
                self.logger.error("Failed to login to system")
                return False
            
            # Navigate to dashboard
            if not self.web_manager.navigate_to_url(Config.DASHBOARD_URL):
                self.logger.error("Failed to navigate to dashboard")
                return False
            
            self.log_manager.log_operation_success("Web automation setup")
            return True
            
        except Exception as e:
            self.log_manager.log_error_with_context(e, "Web automation setup", "Setup")
            return False
    
    def _login_to_system(self) -> bool:
        """Login to the Revolve HR Hub system"""
        try:
            self.log_manager.log_operation_start("System login")
            
            # Find username input
            username_element = self.web_manager.find_element_safe(Config.SELECTORS["username_input"])
            if not username_element:
                self.logger.error("Username input field not found")
                return False
            
            # Find password input
            password_element = self.web_manager.find_element_safe(Config.SELECTORS["password_input"])
            if not password_element:
                self.logger.error("Password input field not found")
                return False
            
            # Find login button
            login_button = self.web_manager.find_element_safe(Config.SELECTORS["login_button"])
            if not login_button:
                self.logger.error("Login button not found")
                return False
            
            # Input credentials
            if not self.web_manager.input_text_safe(username_element, Config.USERNAME, "Username"):
                return False
            
            if not self.web_manager.input_text_safe(password_element, Config.PASSWORD, "Password"):
                return False
            
            # Click login
            if not self.web_manager.click_element_safe(login_button, "Login button"):
                return False
            
            # Wait for login to complete (check if we're redirected or if dashboard elements appear)
            time.sleep(Config.WAIT_TIMES["action_completion"])
            
            self.log_manager.log_operation_success("System login")
            return True
            
        except Exception as e:
            self.log_manager.log_error_with_context(e, "System login", "Login")
            return False
    
    def _perform_clock_action(self, action: str) -> bool:
        """Perform the specified clock action (in/out)"""
        try:
            self.log_manager.log_operation_start(f"Clock {action}")
            
            # Find the clock dropdown
            clock_dropdown = self.web_manager.find_element_safe(Config.SELECTORS["clock_dropdown"])
            if not clock_dropdown:
                self.logger.error("Clock dropdown not found")
                return False
            
            # Click the dropdown to open it
            if not self.web_manager.click_element_safe(clock_dropdown, "Clock dropdown"):
                return False
            
            # Wait for dropdown menu to appear and take screenshot
            self.logger.info("Waiting for dropdown menu to appear...")
            time.sleep(2)
            
            # Take screenshot of dropdown open
            dropdown_screenshot = self.web_manager.take_screenshot(f"{self.screenshots_dir}/dropdown_open_{action}_{int(time.time())}.png")
            if dropdown_screenshot:
                self.logger.info(f"Dropdown screenshot saved: {dropdown_screenshot}")
                self.screenshots_taken.append(dropdown_screenshot)
            
            # Find and click the appropriate action button
            if action == "clock_in":
                action_button = self.web_manager.find_element_safe(Config.SELECTORS["clock_in_button"])
                action_description = "Clock In button"
            elif action == "clock_out":
                action_button = self.web_manager.find_element_safe(Config.SELECTORS["clock_out_button"])
                action_description = "Clock Out button"
            else:
                self.logger.error(f"Unknown action: {action}")
                return False
            
            if not action_button:
                self.logger.error(f"{action_description} not found")
                return False
            
            # Click the action button
            if not self.web_manager.click_element_safe(action_button, action_description):
                return False
            
            # Wait for confirmation modal to appear
            self.logger.info("Waiting for confirmation modal to appear...")
            time.sleep(3)
            
            # Take screenshot of confirmation modal
            modal_screenshot = self.web_manager.take_screenshot(f"{self.screenshots_dir}/confirmation_modal_{action}_{int(time.time())}.png")
            if modal_screenshot:
                self.logger.info(f"Confirmation modal screenshot saved: {modal_screenshot}")
                self.screenshots_taken.append(modal_screenshot)
            
            # Handle confirmation modal
            if not self._handle_confirmation_modal():
                self.logger.error("Failed to handle confirmation modal")
                return False
            
            # Wait for action to complete
            time.sleep(Config.WAIT_TIMES["action_completion"])
            
            # Take final screenshot for verification
            final_screenshot = self.web_manager.take_screenshot(f"{self.screenshots_dir}/final_{action}_{int(time.time())}.png")
            if final_screenshot:
                self.logger.info(f"Final screenshot saved: {final_screenshot}")
                self.screenshots_taken.append(final_screenshot)
            
            self.log_manager.log_operation_success(f"Clock {action}")
            return True
            
        except Exception as e:
            self.log_manager.log_error_with_context(e, f"Clock {action}", "Clock action")
            return False
    
    def _handle_confirmation_modal(self) -> bool:
        """Handle the confirmation modal that appears after clicking clock in/out"""
        try:
            self.log_manager.log_operation_start("Confirmation modal handling")
            
            # Look for the confirmation modal elements
            # Based on the HTML structure you found:
            # <div class="modal-footer">
            #   <button data-bb-handler="danger" type="button" class="btn btn-raw2">Cancel</button>
            #   <button data-bb-handler="success" type="button" class="btn our-button">Yes</button>
            # </div>
            
            # Try to find the "Yes" button (confirmation button)
            confirmation_button = None
            
            # Method 1: Look for button with data-bb-handler="success" (most reliable)
            try:
                confirmation_button = self.web_manager.driver.find_element("css selector", "[data-bb-handler='success']")
                self.logger.info("Found confirmation button using data-bb-handler='success'")
            except:
                pass
            
            # Method 2: Look for button with class "our-button"
            if not confirmation_button:
                try:
                    confirmation_button = self.web_manager.driver.find_element("css selector", ".our-button")
                    self.logger.info("Found confirmation button using .our-button class")
                except:
                    pass
            
            # Method 3: Look for any button containing "Yes" text using XPath
            if not confirmation_button:
                try:
                    confirmation_button = self.web_manager.driver.find_element("xpath", "//button[contains(text(), 'Yes')]")
                    self.logger.info("Found confirmation button using XPath text search")
                except:
                    pass
            
            # Method 4: Look for button with specific text content
            if not confirmation_button:
                try:
                    # Find all buttons and check their text
                    buttons = self.web_manager.driver.find_elements("tag name", "button")
                    for button in buttons:
                        try:
                            button_text = button.text.strip()
                            if button_text.lower() == "yes":
                                confirmation_button = button
                                self.logger.info("Found confirmation button by text content: 'Yes'")
                                break
                        except:
                            continue
                except:
                    pass
            
            if not confirmation_button:
                self.logger.error("Confirmation button not found in modal")
                # Take a screenshot to debug
                debug_screenshot = self.web_manager.take_screenshot(f"{self.screenshots_dir}/modal_debug_{int(time.time())}.png")
                if debug_screenshot:
                    self.logger.info(f"Debug screenshot saved: {debug_screenshot}")
                return False
            
            self.logger.info("Confirmation button found, clicking to confirm action...")
            
            # Click the confirmation button
            if not self.web_manager.click_element_safe(confirmation_button, "Confirmation button"):
                return False
            
            self.logger.info("Confirmation button clicked successfully")
            self.log_manager.log_operation_success("Confirmation modal handling")
            return True
            
        except Exception as e:
            self.log_manager.log_error_with_context(e, "Confirmation modal handling", "Modal handling")
            return False

def main():
    """Main entry point"""
    automation = ClockAutomation()
    automation.run()

if __name__ == "__main__":
    main()
