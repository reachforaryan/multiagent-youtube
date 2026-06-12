from pydantic import BaseModel, Field
from typing import Dict, List


class SEOResult(BaseModel):
    title: str = Field(default="", description="The title of the video")
    description: str = Field(default="", description="The description of the video")
    hashtags: List[str] = Field(
        default_factory=list, description="The hashtags of the video"
    )
    keywords: List[str] = Field(
        default_factory=list, description="The keywords of the video"
    )
    hook_line: str = Field(default="", description="The hook line of the video")
    cta_line: str = Field(default="", description="The CTA line of the video")
    seo_score: float = Field(default=0.0, description="The SEO score of the video")
    optimization_notes: Dict[str, str] = Field(
        default_factory=dict,
        description="The optimization notes of the video",
    )
