import requests
import json
import time
import os
from config import API_LOGIN_URL

TOKEN_DIR = "data/tokens"

os.makedirs(TOKEN_DIR, exist_ok=True)


def login_and_save_token(creator):

    res = requests.post(API_LOGIN_URL, json={
        "email_username": creator["email"],
        "password": creator["password"]
    })

    print(f"🔐 Login for creator {creator['username']}")

    if res.status_code != 200:
        raise Exception(f"Login failed (HTTP): {res.text}")

    data = res.json()

    if not data.get("success"):
        raise Exception(f"Login failed (API): {data}")

    token = res.headers.get("token")

    if not token:
        token = data.get("token") or (data.get("data") or {}).get("token")

    if not token:
        raise Exception("Token not found in login response")

    exp = time.time() + (12 * 60 * 60)

    token_file = os.path.join(TOKEN_DIR, f"token_{creator['id']}.json")

    with open(token_file, "w") as f:
        json.dump({"token": token, "exp": exp}, f)

    return token


def get_bearer_token(creator):

    token_file = os.path.join(TOKEN_DIR, f"token_{creator['id']}.json")

    try:

        with open(token_file, "r") as f:

            data = json.load(f)

            if time.time() < data["exp"]:
                return data["token"]

    except:
        pass

    return login_and_save_token(creator)