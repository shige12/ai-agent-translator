import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
MCP_ENDPOINT = os.getenv("MCP_ENDPOINT", "")
DEFAULT_LANG = os.getenv("DEFAULT_LANG", "en")
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "output")
