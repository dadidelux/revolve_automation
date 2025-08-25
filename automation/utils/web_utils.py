"""
Web utilities for Selenium WebDriver operations and element interactions
"""
import time
import logging
from typing import Optional, List
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import (
    TimeoutException, 
    NoSuchElementException, 
    ElementClickInterceptedException,
    WebDriverException
)
from webdriver_manager.chrome import ChromeDriverManager
from config import Config

class WebManager:
    def __init__(self, headless: bool = None):
        self.driver = None
        self.wait = None
        self.headless = headless if headless is not None else Config.HEADLESS
        self.logger = logging.getLogger(__name__)
    
    def setup_driver(self) -> bool:
        """Initialize Chrome WebDriver with appropriate options"""
        try:
            chrome_options = Options()
            
            if self.headless:
                chrome_options.add_argument("--headless")
            
            # Docker-specific options for stability
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-plugins")
            chrome_options.add_argument("--remote-debugging-port=9222")
            chrome_options.add_argument("--disable-background-timer-throttling")
            chrome_options.add_argument("--disable-backgrounding-occluded-windows")
            chrome_options.add_argument("--disable-renderer-backgrounding")
            chrome_options.add_argument("--disable-features=TranslateUI")
            chrome_options.add_argument("--disable-ipc-flooding-protection")
            
            # Remove problematic options that can break authentication
            # chrome_options.add_argument("--disable-images")
            # chrome_options.add_argument("--disable-javascript") 
            # chrome_options.add_argument("--disable-web-security")
            # chrome_options.add_argument("--allow-running-insecure-content")
            
            # User agent to avoid detection
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            
            # Setup ChromeDriver - handle Docker environment
            import os
            chrome_path = os.getenv('CHROME_BIN', '/usr/bin/google-chrome')
            chrome_options.binary_location = chrome_path
            
            try:
                # Try to use ChromeDriverManager first
                service = Service(ChromeDriverManager().install())
            except Exception as e:
                self.logger.warning(f"ChromeDriverManager failed: {e}, trying system chromedriver")
                # Fallback to system chromedriver (should be installed in Docker)
                service = Service('/usr/bin/chromedriver')
            
            # Create driver
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.implicitly_wait(Config.IMPLICIT_WAIT)
            self.driver.set_page_load_timeout(Config.BROWSER_TIMEOUT)
            
            # Setup wait
            self.wait = WebDriverWait(self.driver, Config.WAIT_TIMES["element_visible"])
            
            self.logger.info("Chrome WebDriver initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize WebDriver: {str(e)}")
            return False
    
    def navigate_to_url(self, url: str) -> bool:
        """Navigate to specified URL with retry logic"""
        for attempt in range(Config.MAX_RETRIES):
            try:
                self.logger.info(f"Navigating to: {url} (attempt {attempt + 1})")
                self.driver.get(url)
                
                # Wait for page to load
                WebDriverWait(self.driver, Config.WAIT_TIMES["page_load"]).until(
                    lambda driver: driver.execute_script("return document.readyState") == "complete"
                )
                
                self.logger.info(f"Successfully navigated to: {url}")
                return True
                
            except TimeoutException:
                self.logger.warning(f"Page load timeout on attempt {attempt + 1}")
                if attempt < Config.MAX_RETRIES - 1:
                    time.sleep(Config.RETRY_DELAY)
                continue
                
            except Exception as e:
                self.logger.error(f"Navigation error on attempt {attempt + 1}: {str(e)}")
                if attempt < Config.MAX_RETRIES - 1:
                    time.sleep(Config.RETRY_DELAY)
                continue
        
        self.logger.error(f"Failed to navigate to {url} after {Config.MAX_RETRIES} attempts")
        return False
    
    def find_element_safe(self, selector: str, timeout: int = None) -> Optional[webdriver.remote.webelement.WebElement]:
        """Find element safely with multiple selector strategies"""
        if timeout is None:
            timeout = Config.WAIT_TIMES["element_visible"]
        
        # Try different selector strategies
        selectors = [
            (By.CSS_SELECTOR, selector),
            (By.XPATH, f"//*[contains(@class, '{selector.replace('.', '')}')]"),
            (By.XPATH, f"//*[contains(@data-bind, '{selector}')]"),
        ]
        
        for by, selector_value in selectors:
            try:
                element = WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((by, selector_value))
                )
                return element
            except TimeoutException:
                continue
        
        self.logger.warning(f"Element not found with selector: {selector}")
        return None
    
    def find_element_clickable(self, selector: str, timeout: int = None) -> Optional[webdriver.remote.webelement.WebElement]:
        """Find clickable element safely"""
        if timeout is None:
            timeout = Config.WAIT_TIMES["element_clickable"]
        
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
            )
            return element
        except TimeoutException:
            self.logger.warning(f"Clickable element not found: {selector}")
            return None
    
    def click_element_safe(self, element: webdriver.remote.webelement.WebElement, description: str = "") -> bool:
        """Click element safely with retry logic"""
        for attempt in range(Config.MAX_RETRIES):
            try:
                # Scroll element into view
                self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
                time.sleep(0.5)
                
                # Click element
                element.click()
                
                self.logger.info(f"Successfully clicked element: {description}")
                return True
                
            except ElementClickInterceptedException:
                self.logger.warning(f"Element click intercepted on attempt {attempt + 1}")
                if attempt < Config.MAX_RETRIES - 1:
                    time.sleep(Config.RETRY_DELAY)
                    continue
                    
            except Exception as e:
                self.logger.error(f"Click error on attempt {attempt + 1}: {str(e)}")
                if attempt < Config.MAX_RETRIES - 1:
                    time.sleep(Config.RETRY_DELAY)
                    continue
        
        self.logger.error(f"Failed to click element {description} after {Config.MAX_RETRIES} attempts")
        return False
    
    def input_text_safe(self, element: webdriver.remote.webelement.WebElement, text: str, description: str = "") -> bool:
        """Input text safely with retry logic"""
        for attempt in range(Config.MAX_RETRIES):
            try:
                # Clear existing text
                element.clear()
                time.sleep(0.2)
                
                # Input new text
                element.send_keys(text)
                
                self.logger.info(f"Successfully input text to element: {description}")
                return True
                
            except Exception as e:
                self.logger.error(f"Text input error on attempt {attempt + 1}: {str(e)}")
                if attempt < Config.MAX_RETRIES - 1:
                    time.sleep(Config.RETRY_DELAY)
                    continue
        
        self.logger.error(f"Failed to input text to element {description} after {Config.MAX_RETRIES} attempts")
        return False
    
    def wait_for_element(self, selector: str, timeout: int = None, condition: str = "visible") -> bool:
        """Wait for element with specified condition"""
        if timeout is None:
            timeout = Config.WAIT_TIMES["element_visible"]
        
        try:
            if condition == "visible":
                WebDriverWait(self.driver, timeout).until(
                    EC.visibility_of_element_located((By.CSS_SELECTOR, selector))
                )
            elif condition == "clickable":
                WebDriverWait(self.driver, timeout).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                )
            elif condition == "present":
                WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
            
            return True
            
        except TimeoutException:
            self.logger.warning(f"Element {selector} not {condition} within {timeout} seconds")
            return False
    
    def get_page_title(self) -> str:
        """Get current page title"""
        try:
            return self.driver.title
        except:
            return "Unknown"
    
    def get_current_url(self) -> str:
        """Get current page URL"""
        try:
            return self.driver.current_url
        except:
            return "Unknown"
    
    def take_screenshot(self, filename: str = None) -> Optional[str]:
        """Take screenshot and save to file"""
        try:
            if filename is None:
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            
            self.driver.save_screenshot(filename)
            self.logger.info(f"Screenshot saved: {filename}")
            return filename
            
        except Exception as e:
            self.logger.error(f"Failed to take screenshot: {str(e)}")
            return None
    
    def close_driver(self):
        """Close WebDriver and cleanup"""
        try:
            if self.driver:
                self.driver.quit()
                self.logger.info("WebDriver closed successfully")
        except Exception as e:
            self.logger.error(f"Error closing WebDriver: {str(e)}")
        finally:
            self.driver = None
            self.wait = None
