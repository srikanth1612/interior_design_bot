from openai import OpenAI
import base64
import os

from dotenv import load_dotenv
import requests

# Load environment variables from .env file early so that the
# OpenAI client can read the API key when the module is imported.
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
ASSETS_DIR = "storage/unsplash_images"

def generate_images_from_base(base_image_path: str, angle_prompts: list):
    """
    Generate 4 new images based on prompts.
    Base image is not edited directly.
    It is assumed prompts already preserve identity.
    """

    generated_paths = []

    for shot in angle_prompts:
        try:
            print(f"Generating image for: {shot['name']}")

            response = client.images.generate(
                model="gpt-image-1",
                prompt=shot["prompt"],
                size="1024x1536"  # vertical reel format
            )

            image_base64 = response.data[0].b64_json

            if not image_base64:
                raise ValueError("No image data returned from API")

            image_bytes = base64.b64decode(image_base64)

            output_path = os.path.join(
                ASSETS_DIR,
                f"{shot['name']}.png"
            )

            with open(output_path, "wb") as f:
                f.write(image_bytes)

            generated_paths.append(output_path)

        except Exception as e:
            print(f"Error generating {shot['name']}: {e}")

    return generated_paths