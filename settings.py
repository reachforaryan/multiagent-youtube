import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    OPENAI_API_KEY: str = os.environ["OPENAI_API_KEY"]
    OPENAI_MODEL: str = os.environ["OPENAI_MODEL"]
    ELEVENLABS_API_KEY: str = os.environ["ELEVENLABS_API_KEY"]


settings = Settings()
