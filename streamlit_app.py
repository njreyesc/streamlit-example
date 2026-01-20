#!/usr/bin/env python
"""
Website Registration Monitor
Monitors specified URLs for registration availability and sends Telegram alerts.
"""
import os
import sys
import time
import logging
from pathlib import Path
from typing import Optional

import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('monitor.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class TelegramNotifier:
    """Handles sending notifications via Telegram bot."""

    def __init__(self, bot_token: str, chat_id: str):
        """
        Initialize Telegram notifier.

        Args:
            bot_token: Telegram bot API token
            chat_id: Telegram chat ID to send messages to
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    def send_message(self, text: str) -> bool:
        """
        Send a message to Telegram.

        Args:
            text: Message text to send

        Returns:
            True if message was sent successfully, False otherwise
        """
        try:
            payload = {"chat_id": self.chat_id, "text": text}
            response = requests.post(self.api_url, data=payload, timeout=10)
            response.raise_for_status()
            logger.info(f"Telegram message sent: {text}")
            return True
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to send Telegram message: {e}")
            return False


class WebsiteMonitor:
    """Monitors websites for specific content changes."""

    def __init__(self, notifier: TelegramNotifier):
        """
        Initialize website monitor.

        Args:
            notifier: TelegramNotifier instance for sending alerts
        """
        self.notifier = notifier
        self.temp_file = Path("page_source.txt")

    def _get_chrome_driver(self) -> webdriver.Chrome:
        """
        Create and configure Chrome WebDriver.

        Returns:
            Configured Chrome WebDriver instance
        """
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")

        return webdriver.Chrome(options=chrome_options)

    def check_page(self, url: str, search_string: str) -> Optional[bool]:
        """
        Check if a specific string exists on a webpage.

        Args:
            url: URL to check
            search_string: String to search for on the page

        Returns:
            True if string found, False if not found, None if error occurred
        """
        driver = None
        try:
            logger.info(f"Checking URL: {url}")

            # Initialize Chrome driver
            driver = self._get_chrome_driver()

            # Load the page
            driver.get(url)
            driver.implicitly_wait(10)

            # Get page source
            page_source = driver.page_source

            # Write to temporary file for debugging
            with open(self.temp_file, "w", encoding="utf-8") as f:
                f.write(page_source)

            # Read and search for substring
            with open(self.temp_file, "r", encoding="utf-8") as f:
                content = f.read()

            # Check if search string exists
            index = content.find(search_string)

            if index != -1:
                logger.info(f"String '{search_string}' found at index {index}")
                self.notifier.send_message(
                    f"Alert: Element '{search_string}' found on {url}\n"
                    f"Registration appears to be CLOSED."
                )
                return True
            else:
                logger.info(f"String '{search_string}' not found - registration may be open")
                self.notifier.send_message(
                    f"Alert: Element '{search_string}' not found on {url}\n"
                    f"Registration may be OPEN!"
                )
                return False

        except WebDriverException as e:
            logger.error(f"WebDriver error while checking {url}: {e}")
            self.notifier.send_message(f"Error monitoring {url}: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error while checking {url}: {e}")
            self.notifier.send_message(f"Unexpected error monitoring {url}: {str(e)}")
            return None
        finally:
            if driver:
                driver.quit()

    def cleanup(self):
        """Clean up temporary files."""
        try:
            if self.temp_file.exists():
                self.temp_file.unlink()
        except Exception as e:
            logger.warning(f"Failed to clean up temp file: {e}")


def load_config():
    """
    Load configuration from environment variables.

    Returns:
        dict: Configuration dictionary

    Raises:
        ValueError: If required environment variables are missing
    """
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        raise ValueError(
            "Missing required environment variables: TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID\n"
            "Please set these in your environment or .env file"
        )

    return {
        "bot_token": bot_token,
        "chat_id": chat_id,
        "check_interval": int(os.getenv("CHECK_INTERVAL", "30")),  # seconds
        "search_string": os.getenv("SEARCH_STRING", "нитЕ"),  # default search string
        "urls": [
            "https://park-hodynskoepole.timepad.ru/event/2486709/",
            "https://park-hodynskoepole.timepad.ru/event/2486530/"
        ]
    }


def main():
    """Main monitoring loop."""
    try:
        # Load configuration
        config = load_config()
        logger.info("Configuration loaded successfully")

        # Initialize components
        notifier = TelegramNotifier(config["bot_token"], config["chat_id"])
        monitor = WebsiteMonitor(notifier)

        # Send startup message
        notifier.send_message("Website monitor started successfully")
        logger.info("Monitor started - entering main loop")

        # Main monitoring loop
        while True:
            for url in config["urls"]:
                monitor.check_page(url, config["search_string"])
                time.sleep(5)  # Small delay between URL checks

            logger.info(f"Sleeping for {config['check_interval']} seconds")
            time.sleep(config["check_interval"])

    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Monitor stopped by user")
        if 'monitor' in locals():
            monitor.cleanup()
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error in main loop: {e}")
        if 'notifier' in locals():
            notifier.send_message(f"Monitor crashed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
