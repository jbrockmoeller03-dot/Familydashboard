import os

# Base-Pfade (automatische Ermittlung des Projektordners)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
PREVIEW_DIR = os.path.join(BASE_DIR, "static", "previews")
DEFAULT_IMAGE_DIR = os.path.join(BASE_DIR, "static", "default_photos")
CALENDAR_DIR = os.path.join(BASE_DIR,"static","calendar")

# Ordner automatisch anlegen, falls sie noch nicht existieren
for directory in [UPLOAD_DIR, PREVIEW_DIR, DEFAULT_IMAGE_DIR]:
    os.makedirs(directory, exist_ok=True)

# -------------------------------------------------------------
# Display-Einstellungen
# -------------------------------------------------------------
# (Inky Impression  7.3 800x480 Displays)
DISPLAY_WIDTH = 480
DISPLAY_HEIGHT = 800

# Benutzer, welche Fotos hochladen
USER_LIST = [
    "Jarne",
    "Mare"
]
# Längen- und Breitengrad der Heimatstadt
LAT = 53,12
LON = 13,50

# True zum testen
MOCK_DISPLAY = True

# 7-Farben E-Ink Palette (Black, White, Green, Blue, Red, Yellow, Orange)
PALETTE_7COLOR = [
    0, 0, 0,        # Schwarz
    255, 255, 255,  # Weiß
    0, 255, 0,      # Grün
    0, 0, 255,      # Blau
    255, 0, 0,      # Rot
    255, 255, 0,    # Gelb
    255, 128, 0     # Orange
]

# -------------------------------------------------------------
# Zeit- & Zeitplan-Einstellungen
# -------------------------------------------------------------
NIGHT_MODE_START_HOUR = 23  
NIGHT_MODE_END_HOUR = 6     

BUTTON_TIMEOUT_SECONDS = 60

# -------------------------------------------------------------
# GPIO Tasten-Belegung (Raspberry Pi BCM-Nummerierung)
# -------------------------------------------------------------
# Passe die GPIO-Pins an deine Verkabelung oder deinen HAT an
BUTTON_PINS = {
    "HOME_PHOTO": 5,    # Taste 1: Zurück zum Standard-Foto
    "CALENDAR": 6,      # Taste 2: Kalender & Termine anzeigen
    "UPLOADS": 13,      # Taste 3: Hochgeladene Fotos anzeigen
}

# -------------------------------------------------------------
# Webserver & Kalender Einstellungen
# -------------------------------------------------------------
WEB_HOST = "0.0.0.0"
WEB_PORT = 5000

# Trage hier später deine iCal / Google-Kalender Links ein
ICAL_URLS = [
    # "https://calendar.google.com/calendar/ical/.../basic.ics"
]

# Google Drive Ordner
DRIVE_FOLDERS = [
    #0 Gallerie
    "https://drive.google.com/drive/folders/1wNYTDT73jtd1nQMSryF8jSqSHnKeinIm?usp=drive_link",
    #1 Uploads
    "https://drive.google.com/drive/folders/1pRlbeY9_04FBIkh5wY2x2yXEGqnelb5m?usp=drive_link"
]