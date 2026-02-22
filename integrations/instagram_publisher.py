import os
import requests

def post_to_instagram(video_url, caption):
    ig_user_id = os.getenv("IG_USER_ID")
    access_token = os.getenv("IG_ACCESS_TOKEN")
    
    media = requests.post(
        f"https://graph.facebook.com/v18.0/{ig_user_id}/media",
        data={
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption,
            "access_token": access_token
        }
    ).json()
    
    creation_id = media.get("id")
    
    if creation_id:
        requests.post(
            f"https://graph.facebook.com/v18.0/{ig_user_id}/media_publish",
            data={
                "creation_id": creation_id,
                "access_token": access_token
            }
        )
