from moviepy.editor import VideoClip, concatenate_videoclips, AudioFileClip
from moviepy.audio.fx.all import audio_fadein, audio_fadeout
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import numpy as np
import os


WIDTH, HEIGHT = 1080, 1920
FPS = 30
BITRATE = "8000k"

FONT_PATH = os.path.abspath("assets/Montserrat-SemiBold.ttf")
MUSIC_PATH = os.path.abspath("assets/lounge_music.mp3")


def ease_out_cubic(x):
    return 1 - pow(1 - x, 3)


def create_scene(image_path, lines=None, duration=5):


    if isinstance(lines, str):
        lines = [lines]
    bg_img = Image.open(image_path).convert("RGB")
    img_width, img_height = bg_img.size


    target_ratio = WIDTH / HEIGHT
    current_ratio = img_width / img_height

    if current_ratio > target_ratio:
    # Image too wide → crop width
        new_width = int(img_height * target_ratio)
        left = (img_width - new_width) // 2
        bg_img = bg_img.crop((left, 0, left + new_width, img_height))
    else:
    # Image too tall → crop height
        new_height = int(img_width / target_ratio)
        top = (img_height - new_height) // 2
        bg_img = bg_img.crop((0, top, img_width, top + new_height))

    bg_img = bg_img.resize((WIDTH, HEIGHT), Image.LANCZOS)

    base_font_size = 52

    def make_frame(t):

        frame = bg_img.copy()
        draw = ImageDraw.Draw(frame)

        if lines:
            y_base = HEIGHT * 0.65

            for i, line in enumerate(lines):

                line_start = i * 0.8
                raw_progress = (t - line_start) / 0.6
                progress = min(max(raw_progress, 0), 1)

                if progress <= 0:
                    continue

                progress = ease_out_cubic(progress)

                scale = 0.95 + (0.05 * progress)
                font_size = int(base_font_size * scale)
                font = ImageFont.truetype(FONT_PATH, font_size)

                bbox = draw.textbbox((0, 0), line, font=font)
                text_width = bbox[2] - bbox[0]

                x_final = WIDTH - text_width - 80
                x_start = WIDTH + 300
                x = x_start - (x_start - x_final) * progress

                y = y_base + (i * 75)

                draw.text((x+2, y+2), line, font=font, fill=(0, 0, 0))
                draw.text((x, y), line, font=font, fill="white")

        return np.array(frame)

    return VideoClip(make_frame, duration=duration)


def generate_video(image_paths, text_data=None, contact_lines=None):

    if not isinstance(image_paths, list):
        raise Exception("generate_video expects a list of image paths")

    if len(image_paths) < 4:
        raise Exception("At least 4 images required")

    scenes = []

    for idx, img in enumerate(image_paths):

        lines = None
        if text_data and idx < len(text_data["slides"]):
            lines = text_data["slides"][idx]["overlay_lines"]

        scenes.append(create_scene(img, lines, duration=5))

    # Contact Scene
    if contact_lines:
        scenes.append(create_scene(
            image_paths[-1],
            contact_lines,
            duration=4
        ))

    final_video = concatenate_videoclips(scenes)
    total_duration = final_video.duration

    # Add music if available
    if os.path.exists(MUSIC_PATH):
        audio = (
            AudioFileClip(MUSIC_PATH)
            .subclip(0, total_duration)
            .fx(audio_fadein, 2)
            .fx(audio_fadeout, 2)
        )
        final_video = final_video.set_audio(audio)

    os.makedirs("storage", exist_ok=True)
    video_path = f"storage/reel_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"

    final_video.write_videofile(
        video_path,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        bitrate=BITRATE,
        preset="slow",
        threads=4
    )

    return video_path






# from moviepy.editor import VideoClip, AudioFileClip
# from moviepy.audio.fx.all import audio_fadein, audio_fadeout
# from PIL import Image, ImageDraw, ImageFont
# from datetime import datetime
# import numpy as np
# import os
# import math


# WIDTH, HEIGHT = 1080, 1920
# FONT_PATH = os.path.abspath("assets/Montserrat-SemiBold.ttf")
# MUSIC_PATH = os.path.abspath("assets/lounge_music.mp3")


# def ease_out_cubic(x):
#     return 1 - pow(1 - x, 3)


# def generate_video(image_path):

#     image_path = image_path.replace("\\", "/")
#     print("Using image:", image_path)

#     duration = 5

#     bg_img = Image.open(image_path).convert("RGB")
#     bg_img = bg_img.resize((WIDTH, HEIGHT))

#     font_size = 48
#     font = ImageFont.truetype(FONT_PATH, font_size)

#     lines = [
#         "Follow For More Interior Designs",
#         "Contact: +91-XXXXXXXXXX",
#         "@yourhandle"
#     ]

#     def make_frame(t):

#         frame = bg_img.copy()
#         draw = ImageDraw.Draw(frame)

#         y_base = HEIGHT * 0.65

#         for i, line in enumerate(lines):

#             line_start = i * 0.8
#             raw_progress = (t - line_start) / 0.6
#             progress = min(max(raw_progress, 0), 1)

#             if progress <= 0:
#                 continue

#             # --- Apply smooth easing ---
#             progress = ease_out_cubic(progress)

#             # --- Fade in ---
#             alpha = int(255 * progress)

#             # --- Slight scale effect ---
#             scale = 0.95 + (0.05 * progress)
#             scaled_font = ImageFont.truetype(FONT_PATH, int(font_size * scale))

#             bbox = draw.textbbox((0, 0), line, font=scaled_font)
#             text_width = bbox[2] - bbox[0]

#             x_final = WIDTH - text_width - 80
#             x_start = WIDTH + 300
#             x = x_start - (x_start - x_final) * progress

#             y = y_base + (i * 70)

#             draw.text((x, y), line, font=scaled_font, fill=(255, 255, 255))

#         return np.array(frame)

#     clip = VideoClip(make_frame, duration=duration)

#     if os.path.exists(MUSIC_PATH):
#         audio = (
#             AudioFileClip(MUSIC_PATH)
#             .subclip(0, duration)
#             .fx(audio_fadein, 1)
#             .fx(audio_fadeout, 1)
#         )
#         clip = clip.set_audio(audio)

#     video_path = f"storage/video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"

#     clip.write_videofile(
#         video_path,
#         fps=24,
#         codec="libx264",
#         audio_codec="aac"
#     )

#     return video_path

# from moviepy.editor import ImageClip
# from datetime import datetime

# def generate_video(image_path):
#     clip = ImageClip(image_path).set_duration(8).resize((1080,1920))
#     video_path = f"storage/video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
#     clip.write_videofile(video_path, fps=24)
#     return video_path

# from moviepy.editor import (
#     ImageClip,
#     TextClip,
#     CompositeVideoClip,
#     concatenate_videoclips
# )
# from datetime import datetime


# def generate_video(image_path):

#     width, height = 1080, 1920
#     duration_per_scene = 6

#     # --- Text sections (from your AI generated content) ---
#     scenes_text = [
#         "Industrial Pub Lounge\n\nWhere Rustic Charm Meets Modern Energy",

#         "Warm. Inviting. Edgy.\n\nA space buzzing with energy,\nperfect for social gatherings.",

#         "Industrial Pendant Lights\nEdison Bulb Glow\nLED Accents Enhancing Brick Walls",

#         "Reclaimed Wood Bar\nDistressed Leather Seating\nSteel & Copper Accents\nPolished Concrete Floors"
#     ]

#     clips = []

#     for text in scenes_text:

#         # Background Image
#         bg = (
#             ImageClip(image_path)
#             .set_duration(duration_per_scene)
#             .resize((width, height))
#         )

#         # Text Overlay
#         txt = (
#             TextClip(
#                 text,
#                 fontsize=70,
#                 color="white",
#                 size=(width - 150, None),
#                 method="caption",
#                 align="center",
#             )
#             .set_position(("center", "bottom"))
#             .set_duration(duration_per_scene)
#         )

#         final = CompositeVideoClip([bg, txt])
#         clips.append(final)

#     # --- Final Contact Slide ---
#     contact_text = (
#         "Follow Us for More Interior Inspirations\n\n"
#         "📞 Contact: +91-XXXXXXXXXX\n"
#         "🌐 www.yourbrand.com\n"
#         "@yourhandle"
#     )

#     contact_bg = (
#         ImageClip(image_path)
#         .set_duration(5)
#         .resize((width, height))
#     )

#     contact_txt = (
#         TextClip(
#             contact_text,
#             fontsize=75,
#             color="white",
#             size=(width - 150, None),
#             method="caption",
#             align="center",
#         )
#         .set_position("center")
#         .set_duration(5)
#     )

#     contact_clip = CompositeVideoClip([contact_bg, contact_txt])
#     clips.append(contact_clip)

#     # --- Combine all scenes ---
#     final_video = concatenate_videoclips(clips, method="compose")

#     video_path = f"storage/video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"

#     final_video.write_videofile(video_path, fps=24)

#     return video_path
# from moviepy.editor import (
#     ImageClip,
#     concatenate_videoclips,
#     AudioFileClip,
#     vfx
# )
# from moviepy.audio.fx.all import audio_fadein, audio_fadeout
# from PIL import Image, ImageDraw, ImageFont
# from datetime import datetime
# import textwrap
# import os


# # -------- CONFIG --------
# WIDTH, HEIGHT = 1080, 1920
# FONT_PATH = "assets/Montserrat-SemiBold.ttf"
# MUSIC_PATH = "assets/lounge_music.mp3"
# # ------------------------


# def create_text_image(base_image_path, text, output_path):
#     img = Image.open(base_image_path).resize((WIDTH, HEIGHT)).convert("RGBA")

#     # Cinematic dark overlay
#     overlay = Image.new("RGBA", img.size, (0, 0, 0, 140))
#     img = Image.alpha_composite(img, overlay)

#     draw = ImageDraw.Draw(img)
#     font = ImageFont.truetype(FONT_PATH, 85)

#     # Proper wrapping
#     wrapped_text = textwrap.fill(text, width=22)
#     lines = wrapped_text.split("\n")

#     total_height = len(lines) * 110
#     y_text = (HEIGHT - total_height) // 2

#     for line in lines:
#         bbox = draw.textbbox((0, 0), line, font=font)
#         text_width = bbox[2] - bbox[0]
#         x_text = (WIDTH - text_width) // 2

#         draw.text((x_text, y_text), line, font=font, fill="white")
#         y_text += 120

#     img.convert("RGB").save(output_path)


# def generate_video(image_path):

#     duration_per_scene = 6

#     scenes_text = [
#         "Industrial Pub Lounge\nWhere Rustic Charm Meets Modern Energy",

#         "Warm. Inviting. Edgy.\nA space alive with conversation and vibrant energy.",

#         "Industrial Pendant Lights.\nEdison Glow.\nLED Accents Highlight Raw Brick Walls.",

#         "Reclaimed Wood Bar.\nDistressed Leather Seating.\nSteel & Copper Accents."
#     ]

#     clips = []

#     # -------- Create Scenes --------
#     for i, text in enumerate(scenes_text):
#         temp_path = f"storage/temp_scene_{i}.jpg"
#         create_text_image(image_path, text, temp_path)

#         clip = (
#             ImageClip(temp_path)
#             .set_duration(duration_per_scene)
#             .fx(vfx.fadein, 1)
#             .fx(vfx.fadeout, 1)
#             .resize(lambda t: 1 + 0.02 * t)  # slow zoom effect
#         )

#         clips.append(clip)

#     # -------- Final Contact Slide --------
#     contact_text = (
#         "Follow For More Interior Designs\n\n"
#         "Contact: +91-XXXXXXXXXX\n"
#         "@yourhandle"
#     )

#     contact_path = "storage/temp_contact.jpg"
#     create_text_image(image_path, contact_text, contact_path)

#     contact_clip = (
#         ImageClip(contact_path)
#         .set_duration(5)
#         .fx(vfx.fadein, 1)
#         .fx(vfx.fadeout, 1)
#         .resize(lambda t: 1 + 0.02 * t)
#     )

#     clips.append(contact_clip)

#     # -------- Combine All Clips --------
#     final_video = concatenate_videoclips(clips, method="compose")

#     # -------- Add Background Music --------
#     if os.path.exists(MUSIC_PATH):
#         audio = (
#             AudioFileClip(MUSIC_PATH)
#             .subclip(0, final_video.duration)
#             .fx(audio_fadein, 2)
#             .fx(audio_fadeout, 2)
#         )
#         final_video = final_video.set_audio(audio)

#     video_path = f"storage/video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"

#     final_video.write_videofile(
#         video_path,
#         fps=24,
#         codec="libx264",
#         audio_codec="aac"
#     )

#     return video_path