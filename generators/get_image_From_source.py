from io import BytesIO
import os
import requests
from datetime import datetime
from PIL import Image
from dotenv import load_dotenv

# Load environment variables from .env file early so that the
# OpenAI client can read the API key when the module is imported.
load_dotenv()

import json
import random
from io import BytesIO

UNSPLASH_ACCESS_KEY = os.getenv("UNSPLASH_ACCESS_KEY")

SAVE_DIR = "storage/temp_images"
USED_FILE = "storage/used_images.json"

os.makedirs(SAVE_DIR, exist_ok=True)


# ----------------------------
# Used Image ID Tracking
# ----------------------------

def load_used_images():
    if not os.path.exists(USED_FILE):
        return set()
    with open(USED_FILE, "r") as f:
        return set(json.load(f))


def save_used_images(image_ids):
    with open(USED_FILE, "w") as f:
        json.dump(list(image_ids), f)


# ----------------------------
# Quality Scoring Logic
# ----------------------------

def quality_score(image_data):
    resolution_score = image_data["width"] * image_data["height"]
    likes_score = image_data.get("likes", 0) * 2000

    description = (image_data.get("description") or "").lower()
    bonus = 0
    if "modern" in description:
        bonus += 500000
    if "luxury" in description:
        bonus += 500000

    return resolution_score + likes_score + bonus


# ----------------------------
# Fetch & Download Images
# ----------------------------

def fetch_best_images(theme: str, count: int = 5):

    used_images = load_used_images()

    url = "https://api.unsplash.com/photos/random"

    headers = {
        "Authorization": f"Client-ID {UNSPLASH_ACCESS_KEY}"
    }

    params = {
        "query": f"{theme} luxury interior architectural photography",
        "orientation": "portrait",
        "count": 20,
        "content_filter": "high"
    }

    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    results = response.json()

    # 🔥 Remove previously used
    filtered = [img for img in results if img["id"] not in used_images]

    if len(filtered) < count:
        filtered = results  # fallback

    # 🔥 Sort by quality
    filtered.sort(key=quality_score, reverse=True)

    selected = filtered[:count]

    image_paths = []

    for idx, img in enumerate(selected):

        image_url = img["urls"]["regular"]
        download_location = img["links"]["download_location"]

        requests.get(download_location, headers=headers)

        image_response = requests.get(image_url)
        image_response.raise_for_status()

        image = Image.open(BytesIO(image_response.content)).convert("RGB")

        file_path = os.path.join(
            SAVE_DIR,
            f"{theme.replace(' ', '_')}_{idx}.jpg"
        )

        image.save(file_path, "JPEG")
        image_paths.append(file_path)

        used_images.add(img["id"])

    save_used_images(used_images)

    return image_paths