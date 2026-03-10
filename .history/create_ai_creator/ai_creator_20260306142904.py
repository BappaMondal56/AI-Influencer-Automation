from fastapi import FastAPI, HTTPException
import requests
import os
import sys
# Add project root to Python path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)

from create_ai_creator.schema import CreateAICreator
from db.ai_creator_queries import insert_ai_creator

app = FastAPI()

REGISTER_API = "https://beta-admin.fliqzworld.com/api/register"


@app.post("/create-ai-creator")
def create_ai_creator(data: CreateAICreator):

    payload = {
        "utype": data.utype,
        "referral_code": data.referral_code,
        "first_name": data.first_name,
        "last_name": data.last_name,
        "email": data.email,
        "password": data.password,
        "confirm_password": data.confirm_password,
        "phone": data.phone,
        "address": data.address,
        "city": data.city,
        "state": data.state,
        "country": data.country,
        "zipcode": data.zipcode,
        "ssn": data.ssn,
        "categories": data.categories,
        "facebook": data.facebook,
        "instagram": data.instagram,
        "tiktok": data.tiktok,
        "twitter": data.twitter,
        "youtube": data.youtube,
        "website": data.website
    }

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    response = requests.post(REGISTER_API, json=payload, headers=headers)
    print("STATUS:", response.status_code)
    print("RESPONSE:", response.text)

    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.text)

    result = response.json()

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result)

    user_data = result["data"]

    ai_id = insert_ai_creator(data, user_data)

    return {
        "message": "AI creator created",
        "user_id": user_data["id"],
        "username": user_data["username"],
        "ai_creator_id": ai_id
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("create_ai_creator.ai_creator:app", host="0.0.0.0", port=8000, reload=True)