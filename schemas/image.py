from pydantic import BaseModel, Field


class ThumbnailPrompt(BaseModel):
    prompt: str = Field(..., description="Thumbnail prompt generator")
