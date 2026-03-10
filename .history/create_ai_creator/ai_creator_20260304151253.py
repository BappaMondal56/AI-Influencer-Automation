from fastapi import FastAPI, HTTPException
import requests
import os
import sys
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)
from create_ai_creator.schema import CreateAICreator
from db.ai_creator_queries import insert_ai_creator

app = FastAPI()

REGISTER_API = "https://admin.fliqzworld.com/api/register"


@app.post("/create-ai-creator")
def create_ai_creator(data: CreateAICreator):

    # Send exact payload to Laravel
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

    response = requests.post(
        REGISTER_API,
        json=payload,
        headers=headers
    )

    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail=response.text)

    try:
        result = response.json()
    except Exception:
        raise HTTPException(
            status_code=500,
            detail=f"Invalid Laravel response: {response.text}"
        )

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result)

    user_id = result["data"]["id"]
    username = result["data"]["username"]

    ai_id = insert_ai_creator(data, user_id)

    return {
        "message": "AI creator created successfully",
        "user_id": user_id,
        "username": username,
        "ai_creator_id": ai_id
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("create_ai_creator.ai_creator:app", host="0.0.0.0", port=8000, reload=True)