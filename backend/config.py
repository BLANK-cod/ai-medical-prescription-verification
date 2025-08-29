# backend/config.py
import os
from dotenv import load_dotenv
from pydantic import BaseSettings, Field
from typing import List

load_dotenv()

class Settings(BaseSettings):
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS (Streamlit default port 8501)
    CORS_ALLOW_ORIGINS: List[str] = ["http://localhost:8501", "http://127.0.0.1:8501", "*"]

    # IBM Watson NLU (optional)
    IBM_WATSON_URL: str = Field(default="", description="IBM Watson NLU URL")
    IBM_WATSON_APIKEY: str = Field(default="", description="IBM Watson NLU API Key")
    IBM_WATSON_VERSION: str = Field(default="2022-04-07", description="NLU API version")

settings = Settings()
