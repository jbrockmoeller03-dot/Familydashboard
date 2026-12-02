import os
from datetime import datetime
import calendar
from PIL import Image, ImageOps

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

    def fix_exif (self, img_path: str) -> Image.Image:
        with Image.open(img_path) as img:
            fixed_img = ImageOps.exif_transpose(img)
            return fixed_img.convert("RGB")

    def aspect_ratio (self, img: Image.Image) -> Image.Image:
        target_ratio = DISPLAY_WIDTH / DISPLAY_HEIGHT
        img_ratio = img.width / img.height

        if target_ratio == img_ratio:
            return img

        if img_ratio > target_ratio:
            new_width = target_ratio * img.height
            crop_dif = int(img.width - new_width)/2
            cropped_img = img.crop((crop_dif, 0, img.width - crop_dif, img.height))
        else:
            new_height = img.width / target_ratio
            crop_dif = (img.height - new_height)/2
            cropped_img = img.crop((0, crop_dif, img.width, img.height - crop_dif))

        return cropped_img

    def resize (self, img: Image.Image) -> Image.Image:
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