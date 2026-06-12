from pydantic import BaseModel, Field
from typing import List


class Scene(BaseModel):
    scene_id: int = Field(..., description="Scene identification number")
    description: str = Field(..., description="Scene description")
    scene_image_prompt: str = Field(
        ..., description="Prompt that will be used to create an image from the scene"
    )
    image_base64: str = Field(..., description="Scene image")


class Video(BaseModel):
    scenes: List[Scene]
