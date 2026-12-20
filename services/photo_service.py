import os
import logging
import gdown
import config

try:
    from pydrive2.auth import GoogleAuth
    from pydrive2.drive import GoogleDrive
    PYDRIVE_AVAILABLE = True
except ImportError:
    PYDRIVE_AVAILABLE = False

logger = logging.getLogger(__name__)

class GoogleDriveSync:
    def __init__(self):
        self.folder_urls = getattr(config, "DRIVE_FOLDERS", [])
        self.gallerie_dir = config.DEFAULT_IMAGE_DIR
        self.uploads_dir = config.UPLOAD_DIR

    def sync_photos(self):
        if not self.folder_urls:
            logger.warning("Keine DRIVE_FOLDERS in config.py definiert.")
            return

        try:
            logger.info("Synchronisiere Fotos aus Google Drive...")
            
            # Erste URL (falls vorhanden) in Galerie-Ordner laden
            if len(self.folder_urls) > 0 and self.folder_urls[0]:
                gdown.download_folder(
                    url=self.folder_urls[0],
                    output=self.gallerie_dir,
                    quiet=False,
                    use_cookies=False
                )

            # Zweite URL (falls vorhanden) in Uploads-Ordner laden
            if len(self.folder_urls) > 1 and self.folder_urls[1]:
                gdown.download_folder(
                    url=self.folder_urls[1],
                    output=self.uploads_dir,
                    quiet=False,
                    use_cookies=False
                )

            logger.info("Google Drive Sync erfolgreich abgeschlossen!")
        except Exception as e:
            logger.error(f"Fehler beim Google Drive Sync: {e}")

    def delete_drive_uploads(self, folder_id_or_url: str = None) -> bool:
        if not PYDRIVE_AVAILABLE:
            logger.error("PyDrive2 ist nicht installiert. Bitte 'pip install PyDrive2' ausführen.")
            return False

        if not folder_id_or_url and len(self.folder_urls) > 1:
            folder_id_or_url = self.folder_urls[1]

        if not folder_id_or_url:
            logger.error("Keine Ordner-ID oder URL für den Google Drive Uploads-Ordner angegeben.")
            return False

        folder_id = folder_id_or_url.split("/")[-1].split("?")[0]

        try:
            logger.info(f"Starte Löschung der Bilder im Google Drive Uploads-Ordner (ID: {folder_id})...")
            
            gauth = GoogleAuth()
            gauth.LoadCredentialsFile("mycreds.txt")
            if gauth.credentials is None:
                gauth.LocalWebserverAuth()
            elif gauth.access_token_expired:
                gauth.Refresh()
            else:
                gauth.Authorize()
            gauth.SaveCredentialsFile("mycreds.txt")

            drive = GoogleDrive(gauth)

            file_list = drive.ListFile({'q': f"'{folder_id}' in parents and trashed=false"}).GetList()
            
            deleted_count = 0
            for file in file_list:
                file_title = file['title']
                file.Delete()  # Löscht die Datei in Google Drive
                logger.info(f"Datei auf Google Drive gelöscht: {file_title}")
                deleted_count += 1

            logger.info(f"Erfolgreich {deleted_count} Bilder aus dem Google Drive Uploads-Ordner gelöscht.")
            return True

        except Exception as e:
            logger.error(f"Fehler beim Löschen der Fotos auf Google Drive: {e}")
            return False

    def delete_local_photo(self, photo_path: str) -> bool:
        try:
            if os.path.exists(photo_path):
                os.remove(photo_path)
                logger.info(f"Lokales Foto gelöscht: {photo_path}")
                return True
        except Exception as e:
            logger.error(f"Fehler beim Löschen der lokalen Datei {photo_path}: {e}")
        return False

    def clear_uploads(self):
        try:
            for file_name in os.listdir(self.uploads_dir):
                file_path = os.path.join(self.uploads_dir, file_name)
                if os.path.isfile(file_path):
                    os.remove(file_path)
            logger.info("Lokaler Upload-Ordner wurde komplett geleert.")
        except Exception as e:
            logger.error(f"Fehler beim Leeren des lokalen Upload-Ordners: {e}")

    def get_uploaded_photos(self) -> list:

        valid_extensions = ('.jpg', '.jpeg', '.png', '.webp')
        if not os.path.exists(self.uploads_dir):
            return []

        return [
            os.path.join(self.uploads_dir, f)
            for f in os.listdir(self.uploads_dir)
            if f.lower().endswith(valid_extensions)
        ]

    def get_gallery_photos(self) -> list:
        valid_extensions = ('.jpg', '.jpeg', '.png', '.webp')
        if not os.path.exists(self.gallerie_dir):
            return []

        return [
            os.path.join(self.gallerie_dir, f)
            for f in os.listdir(self.gallerie_dir)
            if f.lower().endswith(valid_extensions)
        ]