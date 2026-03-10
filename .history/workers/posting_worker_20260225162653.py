import json
import time
import random
import sys
import os
import requests
# Add project root to Python path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)


from ai_caption_generator.caption import generate_caption
from app_queue.redis_client import get_redis
from auth.token_manager import get_bearer_token
from config import API_POST_URL

MEDIA_DIR = "data/media/images"
# CAPTIONS_FILE = "data/captions.txt"
POSTED_FILE = "data/posted.json"
# USED_CAPTIONS_FILE = "data/used_captions.json"

def load_posted():
    with open(POSTED_FILE, "r") as f:
        return json.load(f)["posted_files"]

def save_posted(posted):
    with open(POSTED_FILE, "w") as f:
        json.dump({"posted_files": posted}, f, indent=2)


# def get_random_caption():
#     with open(CAPTIONS_FILE, "r") as f:
#         lines = [l for l in f.read().splitlines() if l.strip()]

#     with open(USED_CAPTIONS_FILE, "r") as f:
#         used = json.load(f)["used"]

#     available = [c for c in lines if c not in used]

#     if not available:
#         # reset if all captions used
#         available = lines
#         used = []

#     caption = random.choice(available)
#     used.append(caption)

#     with open(USED_CAPTIONS_FILE, "w") as f:
#         json.dump({"used": used}, f, indent=2)

#     return caption

def post_to_api(file_name):
    token = get_bearer_token()

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }
    file_path = os.path.join(MEDIA_DIR, file_name)
    caption = generate_caption(file_path).strip()

    # Remove wrapping quotes if present
    if caption.startswith('"') and caption.endswith('"'):
        caption = caption[1:-1]

    if caption.startswith("'") and caption.endswith("'"):
        caption = caption[1:-1]
    caption = f"{caption} | AI Generated Caption and Automated Post"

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

        file_name = job["file_name"]

        posted = load_posted()
        if file_name in posted:
            print(f"⚠️ Skipping duplicate: {file_name}")
            continue

        time.sleep(random.uniform(5, 10))  # natural delay

        status, text = post_to_api(file_name)
        print("📤 API Response:", status, text)

        if status == 200:
            posted.append(file_name)
            save_posted(posted)
        else:
            print("❌ Failed, will retry later")

if __name__ == "__main__":
    main()