import base64
import json
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

import json

def generate_full_video_content(theme: str, image_count: int = 5):

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": f"""
You are a luxury interior marketing expert.

Return ONLY this exact JSON structure:

{{
  "headline": string,
  "closing": string,
  "slides": [
    {{
      "overlay_lines": [string, string, string]
    }}
  ],
  "caption": string,
  "hashtags": [string]
}}

STRICT RULES:
- slides length must be exactly {image_count}
- Each slide must have exactly 3 overlay lines
- Each overlay line 4–7 words
- Premium cinematic tone
- Caption 2–4 sentences
- 10–15 relevant interior hashtags
- No extra text outside JSON
"""
            },
            {
                "role": "user",
                "content": f"Theme: {theme}"
            }
        ]
    )

    return json.loads(response.choices[0].message.content)


def generate_video_text(theme: str, image_count: int = 5):

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": """
You are a luxury interior marketing copywriter.

Return JSON in this exact format:

{
  "headline": string,
  "closing": string,
  "overlays": [string, string, string, string, string]
}

Rules:
- overlays length must match image count
- Each overlay 4–6 words
- Premium, cinematic tone
- No extra explanation
"""
            },
            {
                "role": "user",
                "content": f"Theme: {theme}. Generate text for {image_count} video slides."
            }
        ]
    )

    return json.loads(response.choices[0].message.content)


def generate_ai_content_from_image(base_image_path, theme):

    with open(base_image_path, "rb") as f:
        image_bytes = f.read()

    image_base64 = base64.b64encode(image_bytes).decode("utf-8")

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": """
You are an expert interior architectural photography director and luxury marketing copywriter.

You MUST return ONLY this exact JSON structure:

{
  "headline": string,
  "closing": string,
  "shots": [
    {
      "name": string,
      "prompt": string,
      "overlay_text": string
    },
    {
      "name": string,
      "prompt": string,
      "overlay_text": string
    },
    {
      "name": string,
      "prompt": string,
      "overlay_text": string
    },
    {
      "name": string,
      "prompt": string,
      "overlay_text": string
    }
  ]
}

STRICT RULES:
- Use the key name exactly "shots"
- Do NOT use "cameraAngles"
- Do NOT use "overlayText"
- Each shot must have unique overlay_text (4–6 words)
- Maintain original room identity
- Do not redesign furniture
- Only change camera perspective clearly
- Prompts must be optimized for photorealistic DSLR interior photography
- No explanation outside JSON
"""
            },
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"Theme: {theme}"},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{image_base64}"
                        }
                    }
                ]
            }
        ]
    )

    content = response.choices[0].message.content

    print("AI RAW RESPONSE:")
    print(content)

    ai_content = json.loads(content)

    # 🔒 Safety validation
    if "shots" not in ai_content:
        raise ValueError(f"Invalid AI structure returned: {ai_content}")

    return ai_content

def generate_ai_content(theme: str):

    system_prompt = """
    You are an expert interior architectural photography director
    and luxury marketing copywriter.

    STRICT RULES:
    - Keep same room identity.
    - Do not redesign furniture.
    - Maintain original layout, materials and lighting mood.
    - Only change camera angle or focus.
    - Prompts must be optimized for photorealistic interior photography.
    - DSLR-style realistic lighting.
    - No CGI look.
    - Return JSON format only.
    - Do not add explanation text outside JSON.
    """

    user_prompt = f"""
    Theme: {theme}

    Return JSON format:

    {{
      "headline": "...",
      "closing": "...",
      "shots": [
        {{
          "name": "front_hero",
          "prompt": "...",
          "overlay_text": "..."
        }},
        {{
          "name": "side_view",
          "prompt": "...",
          "overlay_text": "..."
        }},
        {{
          "name": "wide_view",
          "prompt": "...",
          "overlay_text": "..."
        }},
        {{
          "name": "close_up",
          "prompt": "...",
          "overlay_text": "..."
        }}
      ]
    }}
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.7,
        response_format={"type": "json_object"}
    )
    print("AI content generation response received.")
    print("AI response:", response)
    print("AI content:", response.choices[0].message.content)
    return json.loads(response.choices[0].message.content)

def generate_ai_angle_prompts(theme: str):
    """
    Use OpenAI to dynamically create 4 camera-angle prompts
    based on interior theme.
    """

    system_prompt = """
    You are an expert interior architectural photography director.
    Generate 4 different camera-angle prompts for image-to-image editing.
    
    Rules:
    - Keep same room identity
    - Do not redesign furniture
    - Only change camera angle or focus
    - Make prompts optimized for photorealistic interior photography
    - Return JSON format only
    """

    user_prompt = f"""
    Theme: {theme}

    Generate:
    1. Front hero shot
    2. Side perspective
    3. Wide architectural view
    4. Close-up material detail shot

    Return format:
    [
      {{"name": "...", "prompt": "..."}},
      ...
    ]
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.7
    )

    content = response.choices[0].message.content

    return json.loads(content)

# def generate_creative_prompt(theme):
#     instruction = f'''
# Create a highly detailed cinematic AI image prompt.
# Theme: {theme}
# Include mood, lighting, materials, textures, color palette,
# and ultra realistic photography style.
# '''
#     print(f"Generating prompt for theme: {theme}")
#     print("Instruction for AI:", instruction)

#     response = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[{"role": "user", "content": instruction}],
#         max_tokens=300
#     )
#     print("AI Response received.")
#     print("AI Response content:", response.choices[0].message.content)
#     print("Prompt generation complete.")
#     return response.choices[0].message.content.strip()
