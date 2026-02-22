import os
import requests
import json

def send_preview(video_path, caption):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    
    url = f"https://api.telegram.org/bot{token}/sendVideo"
    
    with open(video_path, "rb") as video:
        requests.post(
            url,
            data={
                "chat_id": chat_id,
                "caption": caption,
                "reply_markup": json.dumps({
                    "inline_keyboard": [[
                        {"text": "Approve", "callback_data": "approve"},
                        {"text": "Reject", "callback_data": "reject"}
                    ]]
                })
            },
            files={"video": video}
        )
