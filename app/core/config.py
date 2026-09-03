import os

from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseModel):
    app_name: str = "Smart Tanker Transport Management System"
    app_version: str = "1.0.0"
    debug: bool = False
    jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "")
    token_expiration_minutes: int = 60

    def __init__(self, **data):
        super().__init__(**data)
        if not self.jwt_secret_key:
            raise ValueError("JWT_SECRET_KEY environment variable is missing or empty.")


settings = Settings()
