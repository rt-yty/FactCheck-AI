import os
from dotenv import load_dotenv

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")
LLM_ID = os.getenv("LLM_ID")
PORT = int(os.getenv("PORT", "8000"))
SEARCH_RESULTS = int(os.getenv("SEARCH_RESULTS", "6"))
HTTP_TIMEOUT = int(os.getenv("HTTP_TIMEOUT", "12"))
MAX_TEXT_CHARS = int(os.getenv("MAX_TEXT_CHARS", "12000"))

HEADERS = {
    "Accept-Language": "ru,en;q=0.9",
}