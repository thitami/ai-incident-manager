# app/config.py
import os
from dotenv import load_dotenv

load_dotenv()

# All values must come from .env file
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Validate required variables
if not DATABASE_URL:
    raise ValueError("DATABASE_URL must be set in .env file")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY must be set in .env file")