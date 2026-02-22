from PIL import Image
import os

def convert_to_png(image_path: str) -> str:
    img = Image.open(image_path)
    png_path = image_path.replace(".jpg", ".png")
    img.save(png_path, "PNG")
    return png_path