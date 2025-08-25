#!/usr/bin/env python3
"""
Slack utility module for sending notifications and screenshots
"""
import os
import time
from datetime import datetime
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class SlackNotifier:
    def __init__(self):
        self.slack_token = os.getenv('SLACK_BOT_TOKEN')
        # Get channel from environment or config
        try:
            from config import Config
            # Priority: SLACK_CHANNEL_AUTOMATION > SLACK_CHANNEL > Config.SLACK_CHANNEL
            self.channel = os.getenv('SLACK_CHANNEL_AUTOMATION') or os.getenv('SLACK_CHANNEL') or Config.SLACK_CHANNEL
            print(f"🔧 Using Slack channel: {self.channel}")
            print(f"🔧 Environment variable used: {'SLACK_CHANNEL_AUTOMATION' if os.getenv('SLACK_CHANNEL_AUTOMATION') else 'SLACK_CHANNEL' if os.getenv('SLACK_CHANNEL') else 'Config.SLACK_CHANNEL'}")
        except ImportError:
            self.channel = os.getenv('SLACK_CHANNEL_AUTOMATION') or os.getenv('SLACK_CHANNEL') or '#revolve-attendance'
            print(f"🔧 Using fallback Slack channel: {self.channel}")
        self.client = None
        
        if self.slack_token:
            try:
                self.client = WebClient(token=self.slack_token)
                print(f"✅ Slack client initialized successfully")
                print(f"📺 Target channel: {self.channel}")
                print(f"🔑 Token: {self.slack_token[:10]}...")
            except Exception as e:
                print(f"❌ Failed to initialize Slack client: {e}")
        else:
            print("⚠️ SLACK_BOT_TOKEN not found in .env - Slack notifications disabled")
    
    def send_notification(self, message, action_type="clock_automation"):
        """Send a text notification to Slack"""
        if not self.client:
            print("⚠️ Slack client not available - skipping notification")
            return False
        
        try:
            # Format the message with timestamp and action type
            formatted_message = f"🕐 *Revolve HR Hub {action_type.title()}*\n"
            formatted_message += f"_Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S PHT')}_\n\n"
            formatted_message += message
            
            response = self.client.chat_postMessage(
                channel=self.channel,
                text=formatted_message,
                mrkdwn=True
            )
            print(f"✅ Slack notification sent successfully")
            return True
            
        except SlackApiError as e:
            print(f"❌ Slack API error: {e.response['error']}")
            return False
        except Exception as e:
            print(f"❌ Error sending Slack notification: {e}")
            return False
    
    def send_screenshot(self, screenshot_path, action_type="clock_automation", description="Screenshot"):
        """Send a screenshot to Slack"""
        if not self.client:
            print("⚠️ Slack client not available - skipping screenshot")
            return False
        
        if not os.path.exists(screenshot_path):
            print(f"⚠️ Screenshot file not found: {screenshot_path}")
            return False
        
        try:
            print(f"📤 Attempting to upload screenshot to channel: {self.channel}")
            # Upload the screenshot
            with open(screenshot_path, 'rb') as file:
                response = self.client.files_upload_v2(
                    channel=self.channel,
                    file=file,
                    title=f"Revolve HR Hub {action_type.title()} - {description}",
                    initial_comment=f"📸 *{description}* from {action_type.replace('_', ' ').title()}"
                )
            
            print(f"✅ Screenshot uploaded to Slack: {description}")
            return True
            
        except SlackApiError as e:
            error_type = e.response['error']
            print(f"❌ Slack API error uploading file: {error_type}")
            
            if error_type == "channel_not_found":
                print(f"💡 Channel '{self.channel}' not found or bot doesn't have access")
                print("   Please:")
                print("   1. Check the channel name spelling in your .env file")
                print("   2. Add the bot to the channel: /invite @your-bot-name")
                print("   3. Verify the bot has permissions to post in the channel")
            elif error_type == "not_in_channel":
                print(f"💡 Bot is not in channel '{self.channel}'")
                print("   Please add the bot to the channel: /invite @your-bot-name")
            elif error_type == "access_denied":
                print(f"💡 Bot doesn't have permission to post in '{self.channel}'")
                print("   Please check bot permissions in your Slack app settings")
            
            return False
        except Exception as e:
            print(f"❌ Error uploading screenshot to Slack: {e}")
            return False
    
    def send_automation_summary(self, action, success, duration, screenshots=None):
        """Send a comprehensive automation summary to Slack"""
        if not self.client:
            print("⚠️ Slack client not available - skipping summary")
            return False
        
        try:
            # Create summary message
            status_emoji = "✅" if success else "❌"
            status_text = "SUCCESS" if success else "FAILED"
            
            message = f"{status_emoji} *Revolve HR Hub Clock Automation Summary*\n"
            message += f"_Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S PHT')}_\n\n"
            message += f"**Action:** {action.replace('_', ' ').title()}\n"
            message += f"**Status:** {status_text}\n"
            message += f"**Duration:** {duration:.2f} seconds\n"
            
            if screenshots:
                message += f"\n**Screenshots Captured:** {len(screenshots)}\n"
                for i, screenshot in enumerate(screenshots, 1):
                    message += f"• {i}. {os.path.basename(screenshot)}\n"
            
            # Send the summary
            response = self.client.chat_postMessage(
                channel=self.channel,
                text=message,
                mrkdwn=True
            )
            
            print(f"✅ Automation summary sent to Slack")
            return True
            
        except SlackApiError as e:
            print(f"❌ Slack API error: {e.response['error']}")
            return False
        except Exception as e:
            print(f"❌ Error sending automation summary: {e}")
            return False
    
    def send_error_notification(self, error_message, context="clock_automation"):
        """Send error notification to Slack"""
        if not self.client:
            print("⚠️ Slack client not available - skipping error notification")
            return False
        
        try:
            message = f"🚨 *Revolve HR Hub {context.title()} - ERROR*\n"
            message += f"_Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S PHT')}_\n\n"
            message += f"**Error:** {error_message}\n"
            message += f"**Context:** {context.replace('_', ' ').title()}"
            
            response = self.client.chat_postMessage(
                channel=self.channel,
                text=message,
                mrkdwn=True
            )
            
            print(f"✅ Error notification sent to Slack")
            return True
            
        except SlackApiError as e:
            print(f"❌ Slack API error: {e.response['error']}")
            return False
        except Exception as e:
            print(f"❌ Error sending error notification: {e}")
            return False
