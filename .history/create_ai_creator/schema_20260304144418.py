from pydantic import BaseModel
from typing import List, Dict


class CreateAICreator(BaseModel):

    # body features
    gender: str
    ethnicity: str
    eye_color: str
    skin_tone: str
    hair_style: str
    hair_color: str
    body_type: str
    age: int
    breast_size: str
    butt_size: str

    # creator info
    name: str
    username: str
    bio: str
    niche: str
    tone: str

    posting_frequency: Dict
    active_hours: Dict

    avatar_style: str
    content_themes: List[str]
    personality_prompt: str

    created_by_admin: str
    is_active: bool = True

    # register API fields
    first_name: str
    last_name: str
    email: str
    password: str
    confirm_password: str

    phone: str
    address: str
    city: str
    state: str
    country: str
    zipcode: str

    ssn: str
    categories: int