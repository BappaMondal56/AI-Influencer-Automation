import json
import time
import random
import sys
import os
import requests
from datetime import datetime

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)

from ai_caption_generator.caption import generate_caption
from app_queue.redis_client import get_redis
from auth.token_manager import get_bearer_token
from config import API_POST_URL

from db.ai_post_queries import mark_processing, mark_posted

MEDIA_DIR = "data/media/images"


def post_to_api(file_name):

    token = get_bearer_token()

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    file_path = os.path.join(MEDIA_DIR, file_name)

    caption = generate_caption(file_path).strip()

    if caption.startswith('"') and caption.endswith('"'):
        caption = caption[1:-1]

    if caption.startswith("'") and caption.endswith("'"):
        caption = caption[1:-1]

    data = {
        "access_type": "public",
        "post_with_story": random.choice(["on", "off"]),
        "text": caption,
        "price": 0,
        "release_date": "",
        "expire_date": ""
    }

    with open(file_path, "rb") as f:

        files = {
            "attachments[0]": f
        }

        res = requests.post(API_POST_URL, headers=headers, data=data, files=files)

    return res.status_code, res.text


def main():

    r = get_redis()

    while True:

        _, raw = r.brpop("ai_post_queue")

        job = json.loads(raw)

        post_id = job["post_id"]
        file_name = job["file_name"]
        scheduled_time = job["scheduled_time"]

        scheduled_time = datetime.fromisoformat(scheduled_time)

        # wait until scheduled time
        while datetime.now() < scheduled_time:
            time.sleep(5)

        locked = mark_processing(post_id)

        if locked == 0:
            continue

        print(f"🚀 Processing post {post_id}")

        time.sleep(random.uniform(5, 10))

        status, text = post_to_api(file_name)

        print("📤 API Response:", status)

        if status == 200:

            try:
                result = json.loads(text)
                platform_post_id = result["data"]["id"]
            except:
                platform_post_id = None

            mark_posted(post_id, platform_post_id)

            print("✅ Post completed:", post_id)

        else:
            print("❌ Failed post:", post_id)


if __name__ == "__main__":
    main()