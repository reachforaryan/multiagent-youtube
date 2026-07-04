import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

load_dotenv()

# Defaults (used when config.yaml is missing or keys are absent)
_DEFAULT_OPENAI_TEXT_MODEL = "gpt-4o-mini"
_DEFAULT_OPENAI_IMAGE_MODEL = "gpt-image-1-mini"
_DEFAULT_OPENAI_IMAGE_SIZE = "1024x1536"
_DEFAULT_OPENAI_IMAGE_QUALITY = "medium"
_DEFAULT_ELEVENLABS_VOICE_ID = "hpp4J3VqNfWAUOO0d1Us"
_DEFAULT_ELEVENLABS_MODEL_ID = "eleven_multilingual_v2"
_DEFAULT_TOPIC = "How to create a YouTube Shorts video"


def _load_config() -> dict:
    """Load the config.yaml file and return a dictionary of the data."""
    config_path = Path(__file__).resolve().parent / "config.yaml"

    if not config_path.is_file():
        return {}

    try:
        with open(config_path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


_config = _load_config()


def _get_openai_text_model() -> str:
    """Get the OpenAI text model from the config.yaml file or the environment variable."""
    return (
        (_config.get("openai") or {}).get("text_model")
        or os.environ.get("OPENAI_MODEL")
        or _DEFAULT_OPENAI_TEXT_MODEL
    )


def _get_openai_image_model() -> str:
    """Get the OpenAI image model from the config.yaml file or the environment variable."""
    return (_config.get("openai") or {}).get(
        "image_model"
    ) or _DEFAULT_OPENAI_IMAGE_MODEL


def _get_openai_image_size() -> str:
    """Get the OpenAI image size from the config.yaml file or the environment variable."""
    return (_config.get("openai") or {}).get("image_size") or _DEFAULT_OPENAI_IMAGE_SIZE


def _get_openai_image_quality() -> str:
    """Get the OpenAI image quality from the config.yaml file or the environment variable."""
    return (_config.get("openai") or {}).get(
        "image_quality"
    ) or _DEFAULT_OPENAI_IMAGE_QUALITY


def _get_voice_id() -> str:
    """Get the ElevenLabs voice ID from the config.yaml file or the environment variable."""
    return (_config.get("voice") or {}).get("voice_id") or _DEFAULT_ELEVENLABS_VOICE_ID


def _get_voice_model_id() -> str:
    """Get the ElevenLabs voice model ID from the config.yaml file or the environment variable."""
    return (_config.get("voice") or {}).get("model_id") or _DEFAULT_ELEVENLABS_MODEL_ID


def _get_topic() -> str:
    """Get the topic from the config.yaml file or the environment variable."""
    return _config.get("topic") or _DEFAULT_TOPIC


class Settings:
    """Settings class for the application."""

    OPENAI_API_KEY: str = os.environ["OPENAI_API_KEY"]
    OPENAI_MODEL: str = _get_openai_text_model()
    OPENAI_IMAGE_MODEL: str = _get_openai_image_model()
    OPENAI_IMAGE_SIZE: str = _get_openai_image_size()
    OPENAI_IMAGE_QUALITY: str = _get_openai_image_quality()
    ELEVENLABS_API_KEY: str = os.environ["ELEVENLABS_API_KEY"]
    ELEVENLABS_VOICE_ID: str = _get_voice_id()
    ELEVENLABS_MODEL_ID: str = _get_voice_model_id()

    TOPIC: str = _get_topic()


settings = Settings()
