from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Settings:
    bot_token: str
    database_path: str = "data/sigma_tax.db"


def load_settings() -> Settings:
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token or token == "put_your_token_here":
        raise RuntimeError("BOT_TOKEN is missing. Copy .env.example to .env and add your token locally.")
    return Settings(bot_token=token, database_path=os.getenv("DATABASE_PATH", "data/sigma_tax.db"))
