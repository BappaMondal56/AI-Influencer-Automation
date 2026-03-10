from fastapi import FastAPI

from ai_creator.route import router as ai_creator_router

app = FastAPI(
    title="AI Influencer Automation API",
    version="1.0"
)

# register routes
app.include_router(ai_creator_router, prefix="/ai")