# from core.theme_engine import get_theme
# from generators.prompt_generator import generate_creative_prompt
# from generators.image_generator import generate_image
# from generators.video_generator import generate_video
# from integrations.telegram_preview import send_preview

# def run():
#     theme = get_theme()
#     print(f"Theme selected: {theme}")
    
#     prompt = generate_creative_prompt(theme)
#     print("\nGenerated Prompt:\n", prompt)
    
#     image_path = generate_image(prompt)
#     video_path = generate_video(image_path)
    
#     # send_preview(video_path, "Preview your new reel and approve.")
#     # print("Preview sent to Telegram.")

# if __name__ == "__main__":
#     run()


# import os
# from generators.video_generator import generate_video

# def get_latest_image():
#     storage_path = "storage"
    
#     if not os.path.exists(storage_path):
#         raise Exception("Storage folder not found.")
    
#     images = [
#         os.path.join(storage_path, f)
#         for f in os.listdir(storage_path)
#         if f.endswith(".png") or f.endswith(".jpg")
#     ]
    
#     if not images:
#         raise Exception("No images found in storage folder.")
    
#     # Get latest created image
#     latest_image = max(images, key=os.path.getctime)
#     return latest_image


# def run():
#     print("DEV MODE: Skipping OpenAI calls")
    
#     image_path = get_latest_image()
#     print(f"Using existing image: {image_path}")
    
#     video_path = generate_video(image_path)
#     print(f"Video generated at: {video_path}")


# if __name__ == "__main__":
#     run()

# load environment variables before importing any generator
# modules that depend on them. This ensures the OPENAI_API_KEY
# from .env is available during import time.
from dotenv import load_dotenv

from generators.ai_image_generator import generate_images_from_base
from generators.get_image_From_source import fetch_best_images
from generators.prompt_generator import generate_ai_angle_prompts, generate_ai_content, generate_ai_content_from_image, generate_full_video_content, generate_video_text
load_dotenv()

import json
import random
import os
import sys
from generators.image_generator import generate_image
from generators.video_generator import generate_video


CONTENT_FILE = "content_plan.json"
MEMORY_FILE = "last_used.json"


def load_content_plan():
    if not os.path.exists(CONTENT_FILE):
        raise Exception("content_plan.json not found.")
    with open(CONTENT_FILE, "r") as f:
        return json.load(f)


def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return {}
    with open(MEMORY_FILE, "r") as f:
        return json.load(f)


def save_memory(data):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f)


def get_random_theme():
    data = load_content_plan()
    memory = load_memory()

    themes = data["themes"]

    # Avoid repeating last item
    if "last_item" in memory:
        themes = [t for t in themes if t["item"] != memory["last_item"]]
        if not themes:
            themes = data["themes"]

    theme = random.choice(themes)
    selected_scenes = random.sample(theme["scenes"], 4)

    save_memory({"last_item": theme["item"]})

    return {
        "item": theme["item"],
        "wood": random.choice(theme["design_variations"]),
        "lighting": random.choice(theme["lighting_options"]),
        "scenes": selected_scenes
    }


def build_prompt(item, wood, lighting, scene):
    return f"""
    Ultra realistic premium interior photography of a {item},
    {wood},
    {lighting},
    Focus on: {scene},
    close-up composition,
    detailed wood grain texture,
    natural realistic shadows,
    architectural magazine style,
    shot with DSLR camera, 50mm lens,
    vertical 9:16 aspect ratio,
    photorealistic, not CGI.
    """


def format_scene_text(scene):
    clean = scene.replace("close-up of ", "")
    clean = clean.replace("full ", "")
    clean = clean.replace("detail", "")
    clean = clean.strip()
    words = clean.split()
    return " ".join(word.capitalize() for word in words)


def run():


    theme = "Luxury Modern Kitchen"

    # 1️⃣ Get 5 images
    # image_paths = fetch_multiple_images(theme, count=5)
    image_paths = fetch_best_images(theme, count=5)

    # 2️⃣ Generate text
    # text_data = generate_video_text(theme, image_count=5)
    text_data = generate_full_video_content(theme, image_count=5)

    # 3️⃣ Create video
    video_path = generate_video(
        image_paths,
        text_data=text_data,
        contact_lines=[
            "Sleek Space Interiors",
            "Contact: +91-8790409383",
            "insta: ipoojaaa"
        ]
    )

    print("Video created:", video_path)
    caption_text = text_data["caption"]
    hashtags = " ".join(text_data["hashtags"])

    final_post_text = f"{caption_text}\n\n{hashtags}"

    print(final_post_text)

     # 4️⃣ Delete images after video
    cleanup_images(image_paths)

    print("Temporary images cleaned up.")


    # theme = "TV unit in a modern living room with natural light"

    # # 1️⃣ Download Unsplash base image
    # base_image_path = fetch_and_download_theme_image(theme)

    # # 2️⃣ Use OpenAI to generate dynamic prompts
    # # ai_content = generate_ai_content(theme)
    # ai_content = generate_ai_content_from_image( base_image_path,
    #     theme
       
    # )

    # angle_prompts = ai_content["shots"]



    # # 3️⃣ Generate 4 new angles from same image
    # generated_images = generate_images_from_base(
    #     base_image_path,
    #     angle_prompts
    # )

    # text_data = {
    # "headline": ai_content["headline"],
    # "overlays": [shot["overlay_text"] for shot in ai_content["shots"]],
    # "closing": ai_content["closing"]
    # }

    # # 4️⃣ Create video
    # video_path = generate_video(
    # generated_images,
    # text_data=text_data,
    # contact_lines=[
    #     "Sleek Space Interiors",
    #     "Contact: +91-8790409383",
    #     "insta: ipoojaaa"
    #     ]
    # )
    # print("✅ Video created successfully:", video_path)
    # print("Starting content generation...\n")

    # try:
    #     plan = get_random_theme()
    # except Exception as e:
    #     print("❌ Failed loading theme:", e)
    #     sys.exit(1)

    # print(f"Selected Item: {plan['item']}")
    # print(f"Wood: {plan['wood']}")
    # print(f"Lighting: {plan['lighting']}")

    # image_paths = []
    # text_data = []

    # for idx, scene in enumerate(plan["scenes"], start=1):

    #     print(f"\nGenerating Image {idx}...")
    #     print(f"Scene Focus: {scene}")

    #     prompt = build_prompt(
    #         plan["item"],
    #         plan["wood"],
    #         plan["lighting"],
    #         scene
    #     )
    #     print("Generated Prompt:\n", prompt)

        # try:
        #     image_path = generate_image(prompt)

        #     if not image_path or not os.path.exists(image_path):
        #         raise Exception("Image not created properly")

        #     image_paths.append(image_path)

        #     # Auto generate text for video
        #     scene_title = format_scene_text(scene)

        #     text_data.append([
        #         plan["wood"],
        #         scene_title
        #     ])

        # except Exception as e:
        #     print(f"❌ Image generation failed:", e)
        #     sys.exit(1)

    # print("\nCreating video...")

    # try:
        # video_path = generate_video(
        #     image_paths,
        #     text_data=text_data,
        #     contact_lines=[
        #         "Sleek Space Interiors",
        #         "Contact: +91-8790409383",
        #         "insta: ipoojaaa"
        #     ]
        # )
    #     print("✅ Video created successfully:", video_path)

    # except Exception as e:
    #     print("❌ Video generation failed:", e)
    #     sys.exit(1)
def cleanup_images(image_paths):
    for path in image_paths:
        if os.path.exists(path):
            os.remove(path)
            print(f"Deleted: {path}")

if __name__ == "__main__":
    run()