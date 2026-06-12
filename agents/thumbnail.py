import base64
import os
from pathlib import Path

from langchain_openai import ChatOpenAI
from logger import logger
from schemas.image import ThumbnailPrompt
from settings import settings
from state import AgentState
from prompts.thumbnail_generator import THUMBAIL_PROMPT_GENERATOR
from tools.image import generate_image
from utils.path_utils import get_project_dir

thumbnail_prompt_llm = ChatOpenAI(
    api_key=settings.OPENAI_API_KEY,
    temperature=0.5,
    model=settings.OPENAI_MODEL,
)
thumbnail_prompt_llm = thumbnail_prompt_llm.bind_tools([generate_image])
thumbnail_prompt_llm = thumbnail_prompt_llm.with_structured_output(
    ThumbnailPrompt,
    method="function_calling",
)


def generate_thumbnail(state: AgentState) -> AgentState:
    """Generate a thumbnail prompt from the script and store it in state.

    Args:
        state: Current agent state with topic and selected_idea (title, opening, development, closing).

    Returns:
        Updated agent state with "thumbnail_prompt" set.
    """
    topic: str = state["topic"]
    title: str = state["selected_idea"]["title"]
    opening: str = state["selected_idea"]["opening"]
    development: str = state["selected_idea"]["development"]
    closing: str = state["selected_idea"]["closing"]
    full_script: str = opening + development + closing
    valid_output: str = """
    {
      "prompt": the prompt that will be used to generate the thumbnail for the video,
    }
    """

    prompt: str = THUMBAIL_PROMPT_GENERATOR.format(
        video_topic=topic,
        video_title=title,
        script=full_script,
        valid_output=valid_output,
    )

    state["thumbnail_prompt"] = thumbnail_prompt_llm.invoke(prompt).prompt
    logger.info("Thumbnail prompt generated.")

    return state


def image_generation_node(state: AgentState) -> AgentState:
    """Generate thumbnail image from thumbnail_prompt and store base64 in state.

    Saves the image to project_dir/images/thumbnail.png if project_dir is set.
    """
    image_base64: str = generate_image.run(state["thumbnail_prompt"])
    state["thumbnail_image_base64"] = image_base64
    logger.info("Thumbnail image generated successfully.")

    project_dir: str = state.get("project_dir") or get_project_dir(
        state["selected_idea"]["title"]
    )
    if project_dir:
        thumbnail_path: str = os.path.join(project_dir, "images", "thumbnail.png")
        Path(project_dir, "images").mkdir(parents=True, exist_ok=True)
        with open(thumbnail_path, "wb") as f:
            f.write(base64.b64decode(image_base64))
        logger.info("Thumbnail saved to {}", thumbnail_path)

    return state
