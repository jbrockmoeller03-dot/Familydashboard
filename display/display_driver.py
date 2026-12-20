import os
import logging
from PIL import Image
import config

logger = logging.getLogger(__name__)

class EInkDisplayDriver:
    """
    Koppelt die Software mit dem physischen E-Ink Display (z.B. Inky Impression 7.3").
    Falls auf dem PC getestet wird (config.MOCK_DISPLAY = True), speichert es 
    eine Vorschau als PNG ab.
    """
    def __init__(self):
        self.width = config.DISPLAY_WIDTH
        self.height = config.DISPLAY_HEIGHT
        self.mock_mode = config.MOCK_DISPLAY
        self._inky = None

        if not self.mock_mode:
            try:
                # Inky Impression 7.3" Treiber laden
                from inky.auto import auto
                self._inky = auto()
                logger.info("Inky Display Hardware erfolgreich initialisiert!")
            except ImportError:
                logger.warning("Inky Bibliothek nicht gefunden. Wechsel in den MOCK-Testmodus.")
                self.mock_mode = True
            except Exception as e:
                logger.error(f"E-Ink Hardware konnte nicht gestartet werden: {e}. Wechsel in den MOCK-Testmodus.")
                self.mock_mode = True

    def display_image(self, image: Image.Image):
        """
        Zeigt das fertig gerenderte Bild auf dem E-Ink Bildschirm an.
        """
        if image.size != (self.width, self.height):
            image = image.resize((self.width, self.height), Image.Resampling.LANCZOS)

        # Vorschau-Datei auf dem Speicher aktualisieren (zum Testen am PC)
        preview_path = os.path.join(config.PREVIEW_DIR, "current_display.png")
        image.save(preview_path)
        logger.info(f"Vorschau-Bild gespeichert unter: {preview_path}")

        # Wenn auf dem echten Pi mit Display gelaufen wird:
        if not self.mock_mode and self._inky:
            try:
                logger.info("Sende Bild an das physische E-Ink Display...")
                self._inky.set_image(image)
                self._inky.show()
                logger.info("E-Ink Aktualisierung abgeschlossen!")
            except Exception as e:
                logger.error(f"Fehler bei der E-Ink Displayausgabe: {e}")
