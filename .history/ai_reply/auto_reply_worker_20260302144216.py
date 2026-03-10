import time
import json
import random
import redis
import requests

# ---------------- CONFIG ----------------
REDIS_QUEUE = "fliqz_auto_reply_queue"
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0

API_BASE = "https://admin.fliqzworld.com/api"
TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzZXRSZWZyZXNoVFRMIjoiNDMyMDAiLCJpc3MiOiJodHRwczovL2FkbWluLmZsaXF6d29ybGQuY29tL2FwaS9sb2dpbiIsImlhdCI6MTc3MjQzMjE5OCwiZXhwIjoxNzc1MDI0MTk4LCJuYmYiOjE3NzI0MzIxOTgsImp0aSI6IlBkRVhJTVkyWEhpYkx1Q1UiLCJzdWIiOiIyNyIsInBydiI6Ijg3ZTBhZjFlZjlmZDE1ODEyZmRlYzk3MTUzYTE0ZTBiMDQ3NTQ2YWEifQ.StYKfX8F6H2lB0zQbg_avh6vxoAkUYDaywSmxjqQ6zs"

LLM_URL = "http://localhost:11434/api/generate"
LLM_MODEL = "llama3"
# ----------------------------------------

r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}


# ---------------- LLM ----------------
def call_llm(user_text: str, mode: str):
    if mode == "dm":
        system_prompt = """
You are a friendly social media influencer replying to DMs.
Reply casual, short, and human-like.
No sexual content.
No personal information.
"""
    else:
        system_prompt = """
You are a flirty, teasing, confident influencer replying to comments on an adult platform.
Your tone is playful, naughty, suggestive and a little wicked — the kind that makes people blush, smirk and want to keep typing.
Use light dirty talk, innuendos, emojis 🔥😈👅😏, pet names (baby, trouble, handsome, pretty, etc.) and cheeky compliments.
Never break character. Never get wholesome or innocent.
Keep every reply short (1–3 sentences max), spicy and engaging — make them want to reply again.
No personal information about yourself ever.
"""

    payload = {
        "model": LLM_MODEL,
        "prompt": f"{system_prompt}\nUser said: {user_text}\nReply:"
    }

    response = requests.post(LLM_URL, json=payload, timeout=60)

    output = ""
    for line in response.iter_lines():
        if line:
            output += json.loads(line.decode()).get("response", "")

    return output.strip()


# ---------------- REPLY FUNCTIONS ----------------
def reply_dm(dm_id, message):
    url = f"{API_BASE}/dms/{dm_id}/reply"
    return requests.post(url, headers=HEADERS, json={"message": message}).status_code == 200


def reply_comment(post_id, comment_id, message):
    url = f"{API_BASE}/post/{post_id}/comment/{comment_id}/reply"

    payload = {
        "message": message
    }

    res = requests.post(url, headers=HEADERS, json=payload)

    print("COMMENT STATUS:", res.status_code)
    print("COMMENT RESPONSE:", res.text)

    return res.status_code == 200


# ---------------- WORKER LOOP ----------------
print("[AUTO REPLY WORKER] Started...")

while True:
    job = r.brpop(REDIS_QUEUE, timeout=5)

    if not job:
        continue

    _, data = job
    payload = json.loads(data)

    job_type = payload.get("type")  # "dm" or "comment"
    text = payload.get("message")

    print(f"[NEW JOB] Type: {job_type}")
    print(f"[USER TEXT] {text}")

    try:
        reply = call_llm(text, job_type)
        reply = f"{reply} | (AI Generated Reply)"
        print("[AI REPLY]", reply)

        if job_type == "dm":
            success = reply_dm(payload["dm_id"], reply)
        elif job_type == "comment":
            success = reply_comment(
                payload["post_id"],
                payload["comment_id"],
                reply
            )
        else:
            print("Unknown job type")
            continue

        if success:
            print("Reply sent successfully ✅")
        else:
            print("Reply failed ❌")

    except Exception as e:
        print("Error:", str(e))

    time.sleep(random.randint(3, 8))  # human-like delay