import requests
from fastapi import APIRouter, HTTPException

from create_ai_creator.schema import CreateAICreator
from db.ai_creator_queries import insert_ai_creator

router = APIRouter()

REGISTER_API = "https://admin.fliqzworld.com/api/register"


@router.post("/create-ai-creator")
def create_ai_creator(data: CreateAICreator):

    payload = {
        "utype": "creator",
        "referral_code": "",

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

        "facebook": "",
        "instagram": "",
        "tiktok": "",
        "twitter": "",
        "youtube": "",
        "website": ""
    }

    # create user
    response = requests.post(REGISTER_API, json=payload)

    result = response.json()

    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result)

    user_id = result["data"]["id"]
    username = result["data"]["username"]

    # save AI creator
    ai_id = insert_ai_creator(data, user_id)

    return {
        "message": "AI Creator created successfully",
        "user_id": user_id,
        "username": username,
        "ai_creator_id": ai_id
    }