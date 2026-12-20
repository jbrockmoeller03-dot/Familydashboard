import os
from datetime import datetime
import calendar
from PIL import Image, ImageOps, ImageDraw, ImageFont

import config
from config import DISPLAY_WIDTH, DISPLAY_HEIGHT


class EInkRenderer:
    def __init__(self):
        palette_data = config.PALETTE_7COLOR + [0] * (768 - len(config.PALETTE_7COLOR))
        self.palette_img = Image.new("P", (1, 1))
        self.palette_img.putpalette(palette_data)

    def dither_image(self, img: Image.Image) -> Image.Image:
        rgb_img = img.convert("RGB")
        dithered = rgb_img.quantize(palette=self.palette_img, dither=Image.Dither.FLOYDSTEINBERG)
        return dithered.convert("RGB")

    def fix_exif(self, img_path: str) -> Image.Image:
        with Image.open(img_path) as img:
            fixed_img = ImageOps.exif_transpose(img)
            return fixed_img.convert("RGB")

    def aspect_ratio(self, img: Image.Image) -> Image.Image:
        target_ratio = DISPLAY_WIDTH / DISPLAY_HEIGHT
        img_ratio = img.width / img.height

        if target_ratio == img_ratio:
            return img

        if img_ratio > target_ratio:
            new_width = target_ratio * img.height
            crop_dif = int((img.width - new_width) / 2)
            cropped_img = img.crop((crop_dif, 0, img.width - crop_dif, img.height))
        else:
            new_height = img.width / target_ratio
            crop_dif = int((img.height - new_height) / 2)
            cropped_img = img.crop((0, crop_dif, img.width, img.height - crop_dif))

        return cropped_img

    def resize(self, img: Image.Image) -> Image.Image:
        scaled_img = img.resize(
            (DISPLAY_WIDTH, DISPLAY_HEIGHT),
            resample=Image.Resampling.LANCZOS
        )
        return scaled_img

    def process_photo(self, img_path: str) -> Image.Image:
        img = self.fix_exif(img_path)
        cropped_img = self.aspect_ratio(img)
        resized_img = self.resize(cropped_img)
        dithered_img = self.dither_image(resized_img)
        return dithered_img

    def render_homescreen(self, weather_data: dict, calendar_events: list, background: Image.Image) -> Image.Image:
        # 1. Hintergrund vorbereiten und um 80% verblassen
        img = background
        if img.size != (DISPLAY_WIDTH, DISPLAY_HEIGHT):
            img = self.aspect_ratio(img)
            img = self.resize(img)

        white_bg = Image.new("RGB", img.size, (255, 255, 255))
        blended_img = Image.blend(img, white_bg, 0.8)

        draw = ImageDraw.Draw(blended_img)

        # -------------------------------------------------------------
        # BEREICH 1: Datum & Uhrzeit Header
        # -------------------------------------------------------------
        now = datetime.now()
        datum_str = now.strftime("%A, %d. %B %Y")
        
        # Header-Balken (Schwarz)
        draw.rectangle([(0, 0), (DISPLAY_WIDTH, 60)], fill=(0, 0, 0))
        draw.text((20, 20), datum_str, fill=(255, 255, 255))

        # -------------------------------------------------------------
        # BEREICH 2: Wetter-Widget
        # -------------------------------------------------------------
        # Blaue/Gelbe Info-Box für Wetter
        draw.rectangle([(20, 80), (DISPLAY_WIDTH - 20, 220)], outline=(0, 0, 255), width=3, fill=(255, 255, 255))
        
        temp = weather_data.get("temp", "--")
        text = weather_data.get("text", "Keine Daten")
        icon = weather_data.get("icon", "🌡️")
        wind = weather_data.get("wind", "--")

        draw.text((40, 95), "WETTER & TEMPERATUR", fill=(0, 0, 255))
        draw.line([(40, 115), (DISPLAY_WIDTH - 40, 115)], fill=(0, 0, 255), width=1)
        
        draw.text((40, 130), f"{icon}  {temp} °C", fill=(0, 0, 0))
        draw.text((40, 160), f"Zustand: {text}", fill=(0, 0, 0))
        draw.text((40, 185), f"Wind: {wind} km/h", fill=(0, 0, 0))

        # -------------------------------------------------------------
        # BEREICH 3: Anstehende Termine
        # -------------------------------------------------------------
        draw.rectangle([(20, 240), (DISPLAY_WIDTH - 20, DISPLAY_HEIGHT - 30)], outline=(255, 0, 0), width=3, fill=(255, 255, 255))
        draw.text((40, 255), "NÄCHSTE TERMINE", fill=(255, 0, 0))
        draw.line([(40, 275), (DISPLAY_WIDTH - 40, 275)], fill=(255, 0, 0), width=1)

        start_y = 295
        if not calendar_events:
            draw.text((40, start_y), "Keine anstehenden Termine", fill=(128, 128, 128))
        else:
            # Flache Liste aus verschachtelten Kalendern erstellen, falls nötig
            all_events = []
            for item in calendar_events:
                if isinstance(item, list):
                    all_events.extend(item)
                elif isinstance(item, dict):
                    all_events.append(item)

            # Zeige die ersten 6 Termine
            for ev in all_events[:6]:
                name = ev.get("name", "Termin")
                ev_date = ev.get("date")
                date_str = str(ev_date) if ev_date else ""
                
                draw.rectangle([(40, start_y), (46, start_y + 25)], fill=(255, 128, 0))
                draw.text((55, start_y), f"{date_str}: {name[:30]}", fill=(0, 0, 0))
                start_y += 45

        # -------------------------------------------------------------
        # E-Ink Dithering anwenden und zurückgeben
        # -------------------------------------------------------------
        return self.dither_image(blended_img)
