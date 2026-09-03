from fastapi import FastAPI

from app.core.config import settings
from app.routers import auth

app = FastAPI(
    title=settings.app_name,
    description="Backend API for the Smart Tanker Transport Management System",
    version=settings.app_version,
)

# Register routers
app.include_router(auth.router)


@app.get("/")
def home():
    return {
        "message": "Smart Tanker API is running successfully!",
        "status": "online",
    }
