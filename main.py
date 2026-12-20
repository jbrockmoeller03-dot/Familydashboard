import os
import time
import logging
from datetime import datetime
from PIL import Image

import config
from display.renderer import EInkRenderer
from display.display_driver import EInkDisplayDriver
from services.weather_service import WeatherService
from services.calender_service import CalenderService
from services.photo_service import GoogleDriveSync

# Logger Konfiguration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger("Main_Controller")


class FamilyDashboardApp:
    def __init__(self):
        logger.info("Starte Family Dashboard System...")
        
        # Subsysteme initialisieren
        self.driver = EInkDisplayDriver()
        self.renderer = EInkRenderer()
        self.weather_service = WeatherService()
        self.calendar_service = CalenderService()
        self.photo_sync = GoogleDriveSync()

        # Systemzustand (HOMESCREEN_MODE, PHOTO_MODE, NIGHT_MODE)
        self.current_state = "HOMESCREEN_MODE"
        self.last_button_time = time.time()
        self.current_photo_index = 0

        # Erster Sync beim Start
        try:
            self.calendar_service.download_calender_data()
        except Exception as e:
            logger.warning(f"Initialer Kalender-Download fehlgeschlagen (offline?): {e}")

        try:
            self.photo_sync.sync_photos()
        except Exception as e:
            logger.warning(f"Initialer Google Drive Sync fehlgeschlagen: {e}")

        # GPIO Tasten am Raspberry Pi anbinden
        self._init_buttons()

    def _init_buttons(self):
        """Initialisiert die physischen Tasten am Raspberry Pi."""
        try:
            from gpiozero import Button
            
            btn_home_pin = config.BUTTON_PINS.get("HOME_PHOTO", 5)
            btn_cal_pin = config.BUTTON_PINS.get("CALENDAR", 6)
            btn_upload_pin = config.BUTTON_PINS.get("UPLOADS", 13)

            self.btn_home = Button(btn_home_pin, bounce_time=0.2)
            self.btn_cal = Button(btn_cal_pin, bounce_time=0.2)
            self.btn_upload = Button(btn_upload_pin, bounce_time=0.2)

            self.btn_home.when_pressed = self.on_button_home
            self.btn_cal.when_pressed = self.on_button_next_photo
            self.btn_upload.when_pressed = self.on_button_uploads

            logger.info("GPIO Tasten erfolgreich registriert!")
        except Exception as e:
            logger.info(f"GPIO Tasten nicht verfügbar (Mock Mode am PC aktiv): {e}")

    def on_button_home(self):
        """Taste 1: Zurück zum Homescreen"""
        logger.info("Taste 1 gedrückt: Wechsle zum Homescreen")
        self.current_state = "HOMESCREEN_MODE"
        self.last_button_time = time.time()
        self.update_display()

    def on_button_next_photo(self):
        """Taste 2: Nächstes Foto anzeigen"""
        logger.info("Taste 2 gedrückt: Wechsle zum Fotomodus")
        self.current_state = "PHOTO_MODE"
        self.last_button_time = time.time()
        self.update_display()

    def on_button_uploads(self):
        """Taste 3: Google Drive Sync manuell anstoßen"""
        logger.info("Taste 3 gedrückt: Synchronisiere Google Drive Fotos...")
        self.photo_sync.sync_photos()
        self.current_state = "PHOTO_MODE"
        self.last_button_time = time.time()
        self.update_display()

    def is_night_time(self) -> bool:
        """Prüft, ob die aktuelle Uhrzeit im Nachtfenster liegt."""
        current_hour = datetime.now().hour
        start = config.NIGHT_MODE_START_HOUR
        end = config.NIGHT_MODE_END_HOUR
        
        if start > end:
            return current_hour >= start or current_hour < end
        return start <= current_hour < end

    def update_display(self):
        """Aktualisiert die Anzeige basierend auf dem aktuellen Zustand."""
        logger.info(f"Aktualisiere Display im Zustand: {self.current_state}")

        if self.is_night_time():
            logger.info("Nachtmodus aktiv - schalte Display stumm.")
            black_img = Image.new("RGB", (config.DISPLAY_WIDTH, config.DISPLAY_HEIGHT), (0, 0, 0))
            dithered = self.renderer.dither_image(black_img)
            self.driver.display_image(dithered)
            return

        if self.current_state == "HOMESCREEN_MODE":
            weather = self.weather_service.get_current_weather()
            events = self.calendar_service.fetch_calendar_data()
            
            # Hintergrundbild laden (oder weißes Ersatzbild)
            gallery_photos = self.photo_sync.get_gallery_photos()
            if gallery_photos:
                bg = Image.open(gallery_photos[0])
            else:
                bg = Image.new("RGB", (config.DISPLAY_WIDTH, config.DISPLAY_HEIGHT), (240, 240, 255))

            final_img = self.renderer.render_homescreen(weather, events, bg)
            self.driver.display_image(final_img)

        elif self.current_state == "PHOTO_MODE":
            photos = self.photo_sync.get_uploaded_photos() or self.photo_sync.get_gallery_photos()
            if photos:
                selected_photo = photos[self.current_photo_index % len(photos)]
                self.current_photo_index += 1
                final_img = self.renderer.process_photo(selected_photo)
            else:
                blank = Image.new("RGB", (config.DISPLAY_WIDTH, config.DISPLAY_HEIGHT), (255, 255, 255))
                final_img = self.renderer.dither_image(blank)
            
            self.driver.display_image(final_img)

    def run_loop(self):
        """Hauptschleife zur periodischen Prüfung & Zeitsteuerung."""
        logger.info("Starte Haupt-Event-Loop...")
        while True:
            try:
                now = time.time()
                
                # Auto-Return zum Homescreen nach Inaktivität im Fotomodus
                if self.current_state == "PHOTO_MODE":
                    if now - self.last_button_time > config.BUTTON_TIMEOUT_SECONDS:
                        logger.info("Timeout abgelaufen: Kehre automatisch zum Homescreen zurück.")
                        self.current_state = "HOMESCREEN_MODE"
                        self.update_display()

                # Alle 15 Minuten Kalender, Wetter & Drive aktualisieren
                if int(now) % 900 == 0:
                    logger.info("Regelmäßiges Hintergrund-Update (Wetter, Kalender & Drive)...")
                    try:
                        self.calendar_service.download_calender_data()
                        self.photo_sync.sync_photos()
                    except Exception:
                        pass
                    self.update_display()

                time.sleep(1)
            except KeyboardInterrupt:
                logger.info("Family Dashboard wird beendet.")
                break
            except Exception as e:
                logger.error(f"Unerwarteter Fehler im Loop: {e}")
                time.sleep(5)


if __name__ == "__main__":
    app = FamilyDashboardApp()
    app.update_display()
    app.run_loop()
