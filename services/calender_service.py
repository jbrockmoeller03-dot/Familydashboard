import os
import time
import config

class CalenderService:
    def __init__(self):
        self.urls = config.ICAL_URLS
        self.cache_file = os.path.join(config.BASE_DIR, "calendar_cache.ics")
        self.last_update_time = 0
        self.update_interval = 900
        self.cached_events = []
