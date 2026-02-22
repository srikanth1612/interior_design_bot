import os
import base64
from openai import OpenAI
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file early so that the
# OpenAI client can read the API key when the module is imported.
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_image(prompt):
    result = client.images.generate(
        model="gpt-image-1",
        prompt=prompt,
        size="1024x1536"
    )

    print("Image generation response received.")

    # Get base64 image data
    image_base64 = result.data[0].b64_json

    # Decode to bytes
    image_bytes = base64.b64decode(image_base64)

    # Ensure storage folder exists
    os.makedirs("storage", exist_ok=True)

    filename = f"storage/image_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"

    with open(filename, "wb") as f:
        f.write(image_bytes)

    print("Image saved at:", filename)

    return filename