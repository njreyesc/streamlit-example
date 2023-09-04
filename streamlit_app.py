#!/usr/bin/env python
from time import sleep
import sched
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.keys import Keys
from selenium.common import exceptions
# This generates options automatically from the options.py file
# and passes them to the Chrome class automatically
#from advanced_selenium_options import Chrome, By
# Import the requests library for sending HTTP requests
import requests


# Import the time library for sleeping
import time
# Define the Telegram bot token and chat ID (replace with your own values)
bot_token = "6390811769:AAH0l4HRvA0YstpHvY_hIRjdGMmpAbu0Az0"
chat_id = "5755699341"

# Define a function to send a message to Telegram
def send_telegram_message(text):
    # Construct the Telegram API URL
    api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    # Define the payload with chat ID and message text
    payload = {"chat_id": chat_id, "text": text}
    # Send a POST request and ignore the response
    requests.post(api_url, data=payload)

scheduler = sched.scheduler(time.time, time.sleep)
now = time.time()
delay = 4 * 60 * 60 # 4 hours in seconds
delay = 60 # 4 hours in seconds
scheduler.enter(delay, 1, send_telegram_message("live check"))

def check_web_page(url):
# Start Chrome
  chrome_options = Options()
  #chrome_options.add_argument('--no-sandbox')
  chrome_options.add_argument("--headless")
  chrome_options.add_argument('--disable-dev-shm-usage')

  driver = webdriver.Chrome(options=chrome_options)

# Wait for the website to load
  driver.get(url)

# Wait for the page to load completely
  driver.implicitly_wait(10)

# Get the page source after executing javascript
  page_source = driver.page_source


    # Print the result to the console
#soup = BeautifulSoup(page_source, "html.parser")
  file = open("demo.txt", "w", encoding="utf-8")

# Write the data to the file
  file.write(page_source)
  file.close()   

# Read the file content
  file = open("demo.txt", "r", encoding="utf-8")
  content = file.read()
# Find the substring "bcd" in the content
  substring = u"\u043d\u0438\u0442\u0435"
  #substring = u"\u0440\u0435\u0433\u0438\u0441\u0442\u0440\u0430\u0446\u0438\u044f \u0437\u0430\u043a\u0440\u044b\u0442\u0430"

# Find the index of the substring in the text
  index = content.find(substring)

# Check if the substring was found or not
  if index != -1:
    # Print the index of the substring
    #print(f"The substring '{substring}' was found at index {index}")
    pass
    send_telegram_message(f"Alert: Element '{substring}' was found at index {index}")
  else:
    # Print a message that the substring was not found
    print(f"The substring '{substring}' was not found")
    send_telegram_message(f"Alert: Element '{substring}' was not found at index {index}. Registration is opened")
  file.close()   
# Print the page source
#print(page_source)

# Close the driver
  driver.quit()


# Loop forever
while True:
    # Run pending scheduled tasks
    check_web_page("https://park-hodynskoepole.timepad.ru/event/2486709/")
    time.sleep(5)
    check_web_page("https://park-hodynskoepole.timepad.ru/event/2486530/")
    # Sleep for one minute
    scheduler.run()
    
    time.sleep(30)
