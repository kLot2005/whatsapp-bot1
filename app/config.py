import os
from dotenv import load_dotenv

load_dotenv()  # загружает переменные из .env

# PostgreSQL
# Railway автоматически предоставляет DATABASE_URL
# Для локального запуска — собираем вручную из отдельных переменных
DATABASE_URL = os.getenv("DATABASE_URL") or (
    "postgresql://{user}:{password}@{host}:{port}/{name}".format(
        user=os.getenv("DB_USER", "myuser"),
        password=os.getenv("DB_PASS", "mypassword"),
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        name=os.getenv("DB_NAME", "whatsapp"),
    )
)

# GPT
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

# Meta WhatsApp Cloud API
META_ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN")
META_PHONE_NUMBER_ID = os.getenv("META_PHONE_NUMBER_ID")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
