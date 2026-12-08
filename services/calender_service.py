import os
import time
import config
from icalendar import Calendar
import requests
from pathlib import Path
from datetime import date, datetime, timedelta
import recurring_ical_events


class CalenderService:
    def __init__(self):
        self.urls = config.ICAL_URLS
        self.cache_path = Path(config.CALENDAR_DIR)
        self.last_update_time = 0
        self.update_interval = 900
        self.cached_events = []

    def download_calender_data(self):
        self.cache_path.mkdir(parents=True, exist_ok=True)
        for i, url in enumerate(self.urls, start=1):
            cache_file = requests.get(url, timeout=15)
            cache_file.raise_for_status()
            calendar_name = f"Calendar{i}"
            Path(self.cache_path / f"{calendar_name}.ics").write_bytes(cache_file.content)    
        
        
    def fetch_calendar_data(self) -> list[list[dict]]:
        folder = Path(self.cache_path)
        calendars = []

        for file in sorted(folder.glob("*.ics")):
            if not file.is_file():
                continue


            cal = Calendar.from_ical(file.read_bytes())
            events = []
            today = date.today()
            tomorrow = today + timedelta(days=1)


            for event in cal.walk("VEVENT"):
                raw_ics_start = event.get("DTSTART")
                if not raw_ics_start:
                    continue
                ics_start = raw_ics_start.dt
                ics_starttime = ics_start.time() 

                
                raw_ics_end = event.get("DEND")
                if not raw_ics_end:
                    continue
                ics_end = raw_ics_end.dt
                ics_endtime = ics_end.time()

                if isinstance(ics_start, datetime):
                    event_date = ics_start.date()
                else:
                    event_date = ics_start

                if event_date == today or event_date == tomorrow:
                    events.append({
                        "name": str(event.get("SUMMARY", "Ohne Titel")),
                        "date": event_date,
                        "start": ics_starttime,
                        "end": ics_endtime,
                        "location": str(event.get("LOCATION", "")),
                        "description": str(event.get("DESCRIPTION", "")),
                    })

            calendars.append(events)
        return calendars
                 




#   // Exeption für kein Internet: früher gespeicherte Termine zeigen und Internetsymbol