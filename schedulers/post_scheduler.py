import random
import json
import os
import sys
from datetime import datetime, timedelta
from apscheduler.schedulers.blocking import BlockingScheduler

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)

from app_queue.redis_client import get_redis
from db.ai_creator_queries import get_active_ai_creators
from db.ai_post_queries import (
    insert_scheduled_post,
    count_posts_today,
    get_used_media
)

REDIS_QUEUE = "ai_post_queue"


def random_time_in_active_hours(active_hours):

    now = datetime.now()

    delay_minutes = random.randint(3, 5)

    scheduled = now + timedelta(minutes=delay_minutes)

    scheduled = scheduled.replace(second=0, microsecond=0)

    return scheduled


# def random_time_in_active_hours(active_hours):

#     start = active_hours["start"]
#     end = active_hours["end"]

#     sh, sm = map(int, start.split(":"))
#     eh, em = map(int, end.split(":"))

#     start_min = sh * 60 + sm
#     end_min = eh * 60 + em

#     rand = random.randint(start_min, end_min)

#     hour = rand // 60
#     minute = rand % 60

#     now = datetime.now()

#     scheduled = now.replace(
#         hour=hour,
#         minute=minute,
#         second=0,
#         microsecond=0
#     )

#     if scheduled < now:
#         scheduled += timedelta(days=1)

#     return scheduled



def schedule_posts():

    r = get_redis()

    creators = get_active_ai_creators()
    print("Creators found:", creators)

    for creator in creators:
        print("Creator ID:", creator["id"])

        creator_id = creator["id"]
        creator_userid = creator["user_id"]

        freq = creator["posting_frequency"]
        max_posts = freq["max_per_day"]

        posts_today = count_posts_today(creator_id)

        if posts_today >= max_posts:
            continue

        posts_needed = max_posts - posts_today

        # ---------------------------
        # Creator specific media path
        # ---------------------------

        creator_media_dir = os.path.join("data", "media", str(creator_userid))
        images_dir = os.path.join(creator_media_dir, "images")
        videos_dir = os.path.join(creator_media_dir, "videos")

        if not os.path.exists(creator_media_dir):
            print(f"No media folder for {creator['username']}")
            continue

        image_files = []
        video_files = []

        if os.path.exists(images_dir):
            image_files = [
                f"images/{f}" for f in os.listdir(images_dir)
                if f.lower().endswith((".jpg", ".jpeg", ".png"))
            ]

        if os.path.exists(videos_dir):
            video_files = [
                f"videos/{f}" for f in os.listdir(videos_dir)
                if f.lower().endswith((".mp4", ".mov", ".webm"))
            ]

        all_media = image_files + video_files

        if not all_media:
            print(f"No media found for {creator['username']}")
            continue

        used_media = get_used_media(creator_id)

        available_media = [
            media for media in all_media if media not in used_media
        ]

        if not available_media:
            print(f"No unused media left for {creator['username']}")
            continue

        for _ in range(posts_needed):

            if not available_media:
                break

            media_url = random.choice(available_media)
            available_media.remove(media_url)

            scheduled_time = random_time_in_active_hours(
                creator["active_hours"]
            )

            post_id = insert_scheduled_post(
                creator_id,
                None,
                None,
                media_url,
                scheduled_time
            )

            job = {
                "post_id": post_id,
                "creator_id": creator_id,
                "file_name": media_url,
                "scheduled_time": scheduled_time.isoformat()
            }

            score = scheduled_time.timestamp()

            r.zadd(REDIS_QUEUE, {json.dumps(job): score})

            print(
                f"📅 Scheduled post {post_id} for {creator['username']} at {scheduled_time}"
            )

    print("✅ Scheduler cycle complete")


scheduler = BlockingScheduler()

scheduler.add_job(
    schedule_posts,
    "interval",
    hours=1,
    next_run_time=datetime.now()
)

scheduler.start()