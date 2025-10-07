import os
from pydantic import BaseModel, Field


class Settings(BaseModel):
    secret_key: str = Field(default=os.getenv("SECRET_KEY", "change-this-secret"))
    algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120")))
    qr_token_expire_seconds: int = Field(default=int(os.getenv("QR_TOKEN_EXPIRE_SECONDS", "30")))
    database_url: str = Field(default=os.getenv("DATABASE_URL", "sqlite:///./app/qr_access.db"))
    scanner_api_keys: dict[str, str] = Field(default_factory=lambda: {
        "hostel": os.getenv("SCANNER_API_KEY_HOSTEL", "hostel-kiosk-secret"),
        "mess": os.getenv("SCANNER_API_KEY_MESS", "mess-kiosk-secret"),
    })

    class Config:
        arbitrary_types_allowed = True


settings = Settings()
