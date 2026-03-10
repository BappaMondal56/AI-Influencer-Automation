from fastapi import FastAPI
import os
import sys
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(PROJECT_ROOT)


from ai_creator.route import router as ai_creator_router

app = FastAPI(
    title="AI Influencer Automation API",
    version="1.0"
)

# register routes
app.include_router(ai_creator_router, prefix="/ai")