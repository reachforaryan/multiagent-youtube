import base64
import os
from pathlib import Path
from typing import Any

from openai import OpenAI
from langchain.tools import tool
from logger import logger
from settings import settings

image_generator = OpenAI(
    api_key=settings.OPENAI_API_KEY,
)


@tool
def generate_image(
    prompt: str,
) -> str:
    """Generate an image from a detailed visual prompt.

    Args:
        prompt: Detailed visual description for image generation.

    Returns:
        Base64-encoded PNG image string.
    """
    result = image_generator.images.generate(
        model="gpt-image-1-mini",
        quality="medium",
        prompt=prompt,
        size="1024x1536",  # vertical (Shorts)
        n=1,
    )

    image_base64: str = result.data[0].b64_json
    logger.debug("Image generated (base64 length: {}).", len(image_base64))
    return image_base64


def save_scene_images(
    scenes: list[dict[str, Any]],
    folder: str = "frames",
) -> list[str]:
    """Save base64 scene images to disk and return their file paths.

    Args:
        scenes: List of scene dicts with key "image_base64".
        folder: Output directory name. Defaults to "frames".

    Returns:
        List of saved image file paths.
    """
    Path(folder).mkdir(exist_ok=True)
    paths: list[str] = []

    for i, scene in enumerate(scenes):
        path: str = os.path.join(folder, f"scene_{i}.png")

        with open(path, "wb") as f:
            f.write(base64.b64decode(scene["image_base64"]))

        paths.append(path)

    logger.info("Saved {} scene images to {}.", len(paths), folder)
    return paths
