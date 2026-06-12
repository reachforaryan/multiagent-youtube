from typing import TypedDict, List, Dict


class Idea(TypedDict):
    title: str
    description: str


class SelectedIdea(TypedDict):
    title: str
    opening: str
    development: str
    closing: str


class Criterion(TypedDict):
    category: str
    description: str
    severity: str


class ValidationResult(TypedDict):
    validation_grade: float
    validation_issues: List[Criterion]
    validation_summary: str


class VideoScenes(TypedDict):
    scene_id: int
    description: str
    scene_image_prompt: str
    image_base64: str


class SEOMetadata(TypedDict):
    title: str
    description: str
    hashtags: List[str]
    keywords: List[str]
    hook_line: str
    cta_line: str
    seo_score: float
    optimization_notes: Dict[str, str]


class AgentState(TypedDict):
    topic: str
    ideas: List[Idea]
    selected_idea: SelectedIdea
    validation: ValidationResult
    project_dir: str
    audio_filename: str

    thumbnail_prompt: str
    thumbnail_image_base64: str

    video_scenes: List[VideoScenes]
    video_output_filename: str

    seo: SEOMetadata
