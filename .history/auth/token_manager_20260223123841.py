import requests
import json
import time
from config import API_LOGIN_URL, AI_EMAIL, AI_PASSWORD

TOKEN_FILE = "data/token.json"

def login_and_save_token():
    res = requests.post(API_LOGIN_URL, json={
        "email": AI_EMAIL,
        "password": AI_PASSWORD
    })

    print("🔎 Login status:", res.status_code)
    print("🔎 Login raw response:", res.text)   # <-- ADD THIS

    if res.status_code != 200:
        raise Exception(f"Login failed: {res.text}")

    data = res.json()
    print("🔎 Login JSON:", data)  
    token = data["access_token"]

    # Assume 12 hours validity (adjust if API returns exp)
    exp = time.time() + (12 * 60 * 60)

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