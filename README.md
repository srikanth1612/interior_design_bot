# Interior Automation System

Folder Structure:

core/               → Theme engine
generators/         → Prompt, Image, Video generation
integrations/       → Telegram + Instagram APIs
storage/            → Generated media files
config/             → Future configs

------------------------------------------------
BEFORE RUNNING
------------------------------------------------

1. Install Python 3.10+
2. pip install -r requirements.txt
3. Set environment variables:

OPENAI_API_KEY
TELEGRAM_BOT_TOKEN
TELEGRAM_CHAT_ID
IG_USER_ID
IG_ACCESS_TOKEN

------------------------------------------------
RUN
------------------------------------------------

python main.py

------------------------------------------------
NEXT STEPS
------------------------------------------------

Deploy to AWS Lambda
Add S3 storage
Add Telegram webhook approval handler
