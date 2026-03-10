import json
import os
from app_queue.redis_client import get_redis

MEDIA_DIR = "data/media/images"

def schedule_jobs():
    r = get_redis()
    files = os.listdir(MEDIA_DIR)

    for f in files:
        job = {
            "file_name": f
        }
        r.lpush("ai_post_queue", json.dumps(job))

    print("✅ Jobs scheduled")

if __name__ == "__main__":
    schedule_jobs()