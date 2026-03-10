import os
from dotenv import load_dotenv

load_dotenv()

API_POST_URL = os.getenv("API_POST_URL")
API_LOGIN_URL = os.getenv("API_LOGIN_URL")
API_REGISTER_URL = os.getenv("API_REGISTER_URL")
AI_EMAIL = os.getenv("AI_EMAIL")
AI_PASSWORD = os.getenv("AI_PASSWORD")

REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = int(os.getenv("REDIS_PORT"))
REDIS_QUEUE = os.getenv("REDIS_QUEUE")

DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")
