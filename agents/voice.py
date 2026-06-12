import os
from pathlib import Path

from logger import logger
from state import AgentState
from elevenlabs.client import ElevenLabs
from settings import settings
from utils.path_utils import get_project_dir, slug_from_title


def generate_voice(state: AgentState) -> AgentState:
    """Generate TTS audio from the selected script and save to an MP3 file.

    Creates scripts/<title_slug>/ with script.txt, images/, images/frames/,
    and saves the MP3 there. Sets state project_dir and audio_filename.
    """
    title: str = state["selected_idea"]["title"]
    opening: str = state["selected_idea"]["opening"]
    development: str = state["selected_idea"]["development"]
    closing: str = state["selected_idea"]["closing"]
    full_script: str = opening + development + closing

    slug: str = slug_from_title(title)
    project_dir: str = get_project_dir(title)
    Path(project_dir).mkdir(parents=True, exist_ok=True)
    Path(project_dir, "images").mkdir(exist_ok=True)
    Path(project_dir, "images", "frames").mkdir(exist_ok=True)

    script_path: str = os.path.join(project_dir, "script.txt")
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(full_script)
    logger.info("Script saved to {}", script_path)

    state["project_dir"] = project_dir

    client: ElevenLabs = ElevenLabs(api_key=settings.ELEVENLABS_API_KEY)
    audio = client.text_to_speech.convert(
        text=full_script,
        voice_id="hpp4J3VqNfWAUOO0d1Us",
        model_id="eleven_multilingual_v2",
    )

    audio_filename: str = os.path.join(project_dir, f"{slug}.mp3")
    state["audio_filename"] = audio_filename
    with open(audio_filename, "wb") as f:
        for chunk in audio:
            f.write(chunk)
    logger.info("Script audio obtained successfully. Saved to {}", audio_filename)

    return state
