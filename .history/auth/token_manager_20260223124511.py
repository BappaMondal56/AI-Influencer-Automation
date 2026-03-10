import requests
import json
import time
from config import API_LOGIN_URL, AI_EMAIL, AI_PASSWORD

TOKEN_FILE = "data/token.json"

def login_and_save_token():
    res = requests.post(API_LOGIN_URL, json={
        "email_username": AI_EMAIL,   # 👈 correct key from Network tab
        "password": AI_PASSWORD
    })

    print("🔎 Login status:", res.status_code)
    print("🔎 Login raw response:", res.text)

    if res.status_code != 200:
        raise Exception(f"Login failed (HTTP): {res.text}")

    data = res.json()

    if not data.get("success"):
        raise Exception(f"Login failed (API): {data}")

    # 🔐 Your API returns token inside headers (access-control-expose-headers: token)
    token = res.headers.get("token")

    if not token:
        # Fallback: sometimes token may also be in JSON body
        token = data.get("token") or (data.get("data") or {}).get("token")

    if not token:
        raise Exception(f"Token not found in response headers/body. Headers: {res.headers}, Body: {data}")

    exp = time.time() + (12 * 60 * 60)  # 12 hours validity assumption

    with open(TOKEN_FILE, "w") as f:
        json.dump({"token": token, "exp": exp}, f)

    return token

def get_bearer_token():
    try:
        with open(TOKEN_FILE, "r") as f:
            data = json.load(f)
            if time.time() < data["exp"]:
                return data["token"]
    except:
        pass

    return login_and_save_token()