from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str
    FIREBASE_CREDENTIALS: str
    FIREBASE_API_KEY: str

    class Config:
        env_file = ".env"

settings = Settings()

