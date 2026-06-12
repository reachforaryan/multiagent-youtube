from pydantic import BaseModel, Field
from typing import List


class TopicIdea(BaseModel):
    topic: str = Field(..., description="Título do tema do vídeo")
    description: str = Field(..., description="Breve descrição do tema")


class TopicIdeas(BaseModel):
    ideas: List[TopicIdea]


class SelectedIdea(BaseModel):
    title: str = Field(..., description="Video Title")
    opening: str = Field(..., description="Theme Opening")
    development: str = Field(..., description="Script Development")
    closing: str = Field(..., description="Closing CTA")
