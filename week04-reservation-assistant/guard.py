import hmac
import os
import time
from datetime import date
from threading import Lock

DAILY_LIMIT = 100  # messages per day, for all visitors together
LIMIT_MESSAGE = "This demo has reached its limit for today. Please try again tomorrow."

lock = Lock()
counter = {"day": None, "messages": 0}


def code_is_set() -> bool:
    return bool(os.getenv("ACCESS_CODE"))


def code_is_right(typed: str) -> bool:
    right = code_is_set() and hmac.compare_digest(typed.encode(), os.environ["ACCESS_CODE"].encode())
    if not right:
        time.sleep(1)  # makes guessing many codes slow
    return right


def use_message() -> bool:
    """Count one message. Returns False if today's limit is already reached."""
    with lock:
        if counter["day"] != date.today():
            counter["day"] = date.today()
            counter["messages"] = 0
        if counter["messages"] >= DAILY_LIMIT:
            return False
        counter["messages"] += 1
        return True