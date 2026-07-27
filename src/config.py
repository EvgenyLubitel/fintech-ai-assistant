import os
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

class Config:
    # AI настройки
    AITUNNEL_API_KEY = os.getenv("AITUNNEL_API_KEY")
    AITUNNEL_BASE_URL = os.getenv("AITUNNEL_BASE_URL", "https://api.aitunnel.ru/v1")
    AI_MODEL = os.getenv("AI_MODEL", "gpt-4o-mini")
    
    # Пути
    DATA_DIR = "data"
    STATIC_DIR = "static"
    
    # Настройки детекции аномалий
    ANOMALY_THRESHOLD = 2.0