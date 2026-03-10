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
from db.ai_creator_queries import get_ai_creator_by_id

# MEDIA_DIR = "data/media/images"
REDIS_QUEUE = "ai_post_queue"


def post_to_api(file_name, creator):

    token = get_bearer_token(creator)

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    file_path = os.path.join(
        "data",
        "media",
        str(creator["user_id"]),
        file_name
    )
########################################################
    ext = os.path.splitext(file_name)[1].lower()

    if ext in [".mp4", ".mov", ".webm"]:
        caption = "Take a look at this 🎬"
    else:
        caption = generate_caption(file_path).strip()
#########################################################
    data = {
        "access_type": "public",
        "post_with_story": random.choice(["on", "off"]),
        "text": caption,
        "price": 0,
        "release_date": "",
        "expire_date": ""
    }

    with open(file_path, "rb") as f:

        files = {"attachments[0]": f}

        res = requests.post(
            API_POST_URL,
            headers=headers,
            data=data,
            files=files,
            timeout=300
        )

    return res.status_code, res.text


def main():
    print("🚀 Starting Posting Worker...")

    r = get_redis()

    while True:

        now = datetime.now().timestamp()

        jobs = r.zrangebyscore(
            REDIS_QUEUE,
            min=0,
            max=now,
            start=0,
            num=1
        )

        if not jobs:
            time.sleep(5)
            continue

        raw = jobs[0]

        r.zrem(REDIS_QUEUE, raw)

        job = json.loads(raw)

        post_id = job["post_id"]
        creator_id = job["creator_id"]
        file_name = job["file_name"]

        creator = get_ai_creator_by_id(creator_id)

        if not creator:
            print("Creator not found")
            continue

        locked = mark_processing(post_id)

        if locked == 0:
            continue

        print(f"🚀 Processing post {post_id} for {creator['username']}")

        time.sleep(random.uniform(5, 10))

        status, text = post_to_api(file_name, creator)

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