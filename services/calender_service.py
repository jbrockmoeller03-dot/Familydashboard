import os
import time
import config
from datetime import datetime, timezone
import requests
from icalendar import Calendar

@dataclass
class CalendarEvent:
    date: str
    summary: str
    start: datetime
    end: Optional[datetime] = None
    location: str = ""

class CalenderService:
    def __init__(self):
        self.urls = config.ICAL_URLS
        self.cache_file = os.path.join(config.BASE_DIR, "calendar_cache.ics")
        self.last_update_time = 0
        self.update_interval = 900
        self.cached_events = []

def fetch_calender_data(self):
    self