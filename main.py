from instagrapi import Client
import time
import datetime
import os
import threading
from flask import Flask

# -----------------------
# CONFIG
# -----------------------
USERNAME = "ayo_water.reminder"
PASSWORD = "water@123"
TARGET_USERS = ["nuh.uh.avani", "manglesh.__.ks"]  # multiple users
MESSAGE = "WATER REMINDER!!!"
DELAY_SECONDS = 30 * 60  # 30 minutes
LOG_FILE = "reminder_log.txt"

# Active windows in UTC (24-hour format)
ACTIVE_WINDOWS = [
    (2.5, 6.5),   # 02:30 - 06:30 UTC (08:00 - 12:00 IST)
    (7.0, 17.5),  # 07:00 - 17:30 UTC (12:30 - 23:00 IST)
    (19.5, 20.5), # 19:30 - 20:30 UTC (01:00 - 02:00 IST next day)
]

# -----------------------
# BOT FUNCTIONS
# -----------------------
def is_within_active_hours():
    now = datetime.datetime.utcnow()  # use UTC time
    hour = now.hour
    minute = now.minute
    current_time = hour + minute / 60  # convert to decimal
    for start, end in ACTIVE_WINDOWS:
        if start <= current_time < end:
            return True
    return False

def log_message(message: str):
    """Write logs to file and print to console"""
    timestamp = datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')
    entry = f"[{timestamp}] {message}\n"
    print(entry.strip())
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry)

def run_bot():
    # Delete old log file at startup
    if os.path.exists(LOG_FILE):
        os.remove(LOG_FILE)

    cl = Client()
    cl.login(USERNAME, PASSWORD)

    # Get user IDs for all target users
    user_ids = [cl.user_id_from_username(u) for u in TARGET_USERS]

    while True:
        if is_within_active_hours():
            cl.direct_send(MESSAGE, user_ids=user_ids)
            log_message(f"Sent reminder to {', '.join(TARGET_USERS)}")
        else:
            log_message("Inactive hours - no reminder sent")
        time.sleep(DELAY_SECONDS)

# -----------------------
# FLASK APP (for UptimeRobot)
# -----------------------
app = Flask(__name__)

@app.route("/")
def home():
    return "Instagram Reminder Bot is running ✅"

# -----------------------
# START BOT IN BACKGROUND
# -----------------------
if __name__ == "__main__":
    # Start bot in a separate thread
    t = threading.Thread(target=run_bot, daemon=True)
    t.start()

    # Start Flask server
    app.run(host="0.0.0.0", port=8080)
