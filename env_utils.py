import os
from pathlib import Path
from dotenv import load_dotenv, set_key

ENV_PATH = Path(__file__).parent / ".env"


def load():
    load_dotenv(ENV_PATH)


def get(key: str) -> str | None:
    return os.getenv(key)


def require(key: str) -> str:
    value = os.getenv(key)
    if not value:
        raise RuntimeError(
            f"Missing required environment variable: {key}\n"
            f"Please set it in your .env file (see .env.example)."
        )
    return value


def save(key: str, value: str):
    set_key(str(ENV_PATH), key, value)
    os.environ[key] = value
