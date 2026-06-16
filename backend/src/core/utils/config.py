from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    environment: str = "development"
    model_dir: str = "models"

def get_settings() -> Settings:
    return Settings()