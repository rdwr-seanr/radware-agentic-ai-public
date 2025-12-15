from pydantic_settings import BaseSettings
from pydantic import EmailStr

class Settings(BaseSettings):
    OPENAI_API_KEY: str
    EMAIL: EmailStr
    PASSWORD: str

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()
