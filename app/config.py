# app/config.py
import os
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    environment: str = "development"
    debug: bool = True
    host: str = "127.0.0.1"
    port: int = 8000
    upload_dir: str = "static/uploads"
    max_file_size: int = 10485760  # 10MB
    allowed_extensions: str = "jpg,jpeg,png,gif,webp"
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        return [ext.strip().lower() for ext in self.allowed_extensions.split(',')]
    
    class Config:
        env_file = ".env.dev"
        env_file_encoding = "utf-8"

def get_settings():
    env = os.getenv("ENVIRONMENT", "development")
    env_file_path = f".env.{env[:4]}"  # .env.dev or .env.prod
    
    class DynamicSettings(Settings):
        class Config:
            env_file = env_file_path 
            env_file_encoding = "utf-8"
    
    return DynamicSettings()

settings = get_settings()
