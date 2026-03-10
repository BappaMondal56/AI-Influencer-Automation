import random
import json
import os
from datetime import datetime, timedelta
from apscheduler.schedulers.blocking import BlockingScheduler

from app_queue.redis_client import get_redis
from db.ai_creator_queries import get_active_ai_creators
from db.ai_post_queries import (
    insert_scheduled_post,
    count_posts_today,
    get_used_media
)

MEDIA_DIR = "data/media/images"


def random_time_in_active_hours(active_hours):

    start = active_hours["start"]
    end = active_hours["end"]

    sh, sm = map(int, start.split(":"))
    eh, em = map(int, end.split(":"))

    start_min = sh * 60 + sm
    end_min = eh * 60 + em

    rand = random.randint(start_min, end_min)

    hour = rand // 60
    minute = rand % 60

    now = datetime.now()

    scheduled = now.replace(
        hour=hour,
        minute=minute,
        second=0,
        microsecond=0
    )

    # prevent past scheduling
    if scheduled < now:
        scheduled = scheduled + timedelta(days=1)

    return scheduled


def schedule_posts():

    r = get_redis()

    creators = get_active_ai_creators()

    jobs = []  # store jobs first

    for creator in creators:

        freq = creator["posting_frequency"]

        min_posts = freq["min_per_day"]
        max_posts = freq["max_per_day"]

        target_today = random.randint(min_posts, max_posts)

        posts_today = count_posts_today(creator["id"])

        if posts_today >= target_today:
            continue

        posts_needed = target_today - posts_today

        # load only images
        all_images = [
            f for f in os.listdir(MEDIA_DIR)
            if f.lower().endswith((".jpg", ".jpeg", ".png"))
        ]

        used_images = get_used_media(creator["id"])

        available_images = [
            img for img in all_images if img not in used_images
        ]

        if not available_images:
            continue

        for _ in range(posts_needed):

            if not available_images:
                break

            media_url = random.choice(available_images)
            available_images.remove(media_url)

            scheduled_time = random_time_in_active_hours(
                creator["active_hours"]
            )

            post_id = insert_scheduled_post(
                creator["id"],
                None,
                None,
                media_url,
                scheduled_time
            )

            jobs.append({
                "post_id": post_id,
                "creator_id": creator["id"],
                "file_name": media_url,
                "scheduled_time": scheduled_time
            })

    # sort jobs by scheduled time
    jobs.sort(key=lambda x: x["scheduled_time"])

    # push to redis
    for job in jobs:

        job["scheduled_time"] = job["scheduled_time"].isoformat()

        r.lpush("ai_post_queue", json.dumps(job))

        print(
            f"📅 Scheduled post {job['post_id']} for creator {job['creator_id']} at {job['scheduled_time']}"
        )

    print("✅ Scheduler cycle complete")


scheduler = BlockingScheduler()

scheduler.add_job(schedule_posts, "interval", hours=1)

scheduler.start()