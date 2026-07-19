import whisper
import os
import re

from langchain_openai import ChatOpenAI
from logger import logger
from schemas.video import Video
from settings import settings
from state import AgentState
from prompts.video_generator import SCENE_BREAKDOWN_PROMPT, SCENE_IMAGE_PROMPT
from tools.image import generate_image, save_scene_images
from utils.path_utils import slug_from_title
from moviepy import (
    ImageClip,
    AudioFileClip,
    CompositeVideoClip,
    TextClip,
    concatenate_videoclips,
)
from moviepy.video.tools.subtitles import SubtitlesClip

scene_llm = ChatOpenAI(
    api_key=settings.OPENAI_API_KEY,
    temperature=0,
    model=settings.OPENAI_MODEL,
).with_structured_output(
    Video,
    method="function_calling",
)


def scene_breakdown_agent(state: AgentState) -> AgentState:
    """Break the script into visual scenes and store them in state.

    Args:
        state: Current agent state with selected_idea (opening, development, closing).

    Returns:
        Updated agent state with "video_scenes" populated (scene_id, description, scene_image_prompt, image_base64).
    """
    opening = state["selected_idea"]["opening"]
    development = state["selected_idea"]["development"]
    closing = state["selected_idea"]["closing"]
    full_script = opening + development + closing
    valid_output = """
    {
      "scene_id": 0,
      "description": scene description,
      "scene_image_prompt": prompt that will be used to create an image from the scene,
      "image_base64": the scene image
    },
    {
      "scene_id": 1,
      "description": scene description,
      "scene_image_prompt": prompt that will be used to create an image from the scene,
      "image_base64": the scene image
    }
    """

    scenes_prompt = SCENE_BREAKDOWN_PROMPT.format(
        script=full_script,
        valid_output=valid_output,
    )

    scenes = scene_llm.invoke(scenes_prompt)

    state["video_scenes"] = [
        {
            "scene_id": scene.scene_id,
            "description": scene.description,
            "scene_image_prompt": scene.scene_image_prompt,
            "image_base64": scene.image_base64,
        }
        for scene in scenes.scenes
    ]

    logger.info("Found {} scenes.", len(state["video_scenes"]))

    return state


def scene_image_generation_node(state: AgentState) -> AgentState:
    """Generate images for each video scene and update scene image_base64 in state.

    Args:
        state: Current agent state with "video_scenes" (each with scene_image_prompt).

    Returns:
        Updated agent state with each scene's "image_base64" set.
    """
    for i, scene in enumerate(state.get("video_scenes", [])):
        image_base64 = generate_image.run(
            SCENE_IMAGE_PROMPT.format(scene_description=scene["scene_image_prompt"])
        )
        scene["image_base64"] = image_base64
        logger.info(
            "Scene {} image generated successfully.",
            scene.get("scene_id", i),
        )

    return state


def whisper_to_subtitle_segments(
    audio_path: str,
) -> list[tuple[tuple[float, float], str]]:
    """Transcribe audio with Whisper and return subtitle segments (English).

    Args:
        audio_path: Path to the audio file (e.g. MP3 from TTS).

    Returns:
        List of ((t_start, t_end), text) for SubtitlesClip, or empty list on error.
    """
    audio_path = os.path.abspath(audio_path)

    if not os.path.isfile(audio_path):
        logger.warning("Whisper: audio file not found {}", audio_path)
        return []

    try:
        model = whisper.load_model("base")
        result = model.transcribe(audio_path, task="translate")
    except Exception as e:
        logger.warning("Whisper transcription failed: {}", e)
        return []

    segments = getattr(result, "segments", result.get("segments", []))
    out = []

    for seg in segments:
        text = (seg.get("text") or getattr(seg, "text", "") or "").strip()

        if not text:
            continue

        start = float(seg.get("start", getattr(seg, "start", 0)))
        end = float(seg.get("end", getattr(seg, "end", 0)))
        out.append(((start, end), text))

    return out


def script_to_subtitle_segments(
    script: str,
    total_duration: float,
) -> list[tuple[tuple[float, float], str]]:
    """Split script into phrase segments and assign time ranges for subtitles.

    Args:
        script: Full script text (opening + development + closing).
        total_duration: Total video/audio duration in seconds.

    Returns:
        List of ((t_start, t_end), text) for SubtitlesClip.
    """
    script = (script or "").strip()

    if not script:
        return []

    segments = [s.strip() for s in re.split(r"[.!?]+\s+", script) if s.strip()]

    if not segments:
        return [((0.0, total_duration), script)]

    segment_duration = total_duration / len(segments)

    return [
        (
            (i * segment_duration, (i + 1) * segment_duration),
            text,
        )
        for i, text in enumerate(segments)
    ]


def add_subtitles(
    video_clip,
    segments: list[tuple[tuple[float, float], str]] | None = None,
    script_fallback: str | None = None,
):
    """Overlay subtitle clips on the video (centered, large, YouTuber-style).

    Args:
        video_clip: Video clip (with audio) to add subtitles to.
        segments: Optional list of ((t_start, t_end), text) from Whisper.
        script_fallback: If segments is empty or None, use this script to build segments.

    Returns:
        Tuple of (CompositeVideoClip with video and subtitles at center,
                  SubtitlesClip to close later, or None if no subtitles).
    """
    if not segments and script_fallback:
        segments = script_to_subtitle_segments(script_fallback, video_clip.duration)

    if not segments:
        return video_clip, None

    max_subtitle_width = int(video_clip.w * 0.88)

    def make_textclip(txt: str):
        font_path = "Arial"

        if os.name == "nt":
            potential_path = os.path.join(
                os.environ.get("WINDIR", "C:\\Windows"), "Fonts", "arial.ttf"
            )

            if os.path.exists(potential_path):
                font_path = potential_path

        return TextClip(
            text=txt,
            font=font_path,
            font_size=62,
            color="white",
            stroke_color="black",
            stroke_width=3,
            method="caption",
            size=(max_subtitle_width, None),
            text_align="center",
        )

    subtitles_clip = SubtitlesClip(segments, make_textclip=make_textclip)
    positioned = subtitles_clip.with_position(("center", "bottom"))
    composite = (
        CompositeVideoClip([video_clip, positioned])
        .with_duration(video_clip.duration)
        .with_audio(video_clip.audio)
    )

    return composite, subtitles_clip


def video_assembly_agent(state: AgentState) -> AgentState:
    """Assemble scene images and audio into a final video file.

    Saves scene images to project_dir/images/frames/, writes video to project_dir/<slug>.mp4.
    """
    project_dir = state["project_dir"]
    title = state["selected_idea"]["title"]
    slug = slug_from_title(title)
    frames_folder = os.path.join(project_dir, "images", "frames")

    image_paths = save_scene_images(state["video_scenes"], folder=frames_folder)
    logger.info("Saved {} scene images to disk.", len(image_paths))

    audio = AudioFileClip(state["audio_filename"])
    duration_per_scene = audio.duration / len(image_paths)

    clips: list = []

    for path in image_paths:
        clip = ImageClip(path).with_duration(duration_per_scene).resized(height=1920)
        clips.append(clip)

    thumbnail_clip = None
    thumbnail_path = os.path.join(project_dir, "images", "thumbnail.png")

    if os.path.exists(thumbnail_path):
        thumbnail_clip = ImageClip(thumbnail_path).with_duration(1).resized(height=1920)
        clips.append(thumbnail_clip)
    else:
        logger.warning(
            "Thumbnail not found at {}; video will not include thumbnail frame at end.",
            thumbnail_path,
        )

    logger.info(f"Concatenating {len(clips)} clips.")

    video = concatenate_videoclips(clips, method="compose")
    final = video.with_audio(audio)

    full_script = (
        state["selected_idea"]["opening"]
        + state["selected_idea"]["development"]
        + state["selected_idea"]["closing"]
    )
    audio_path = os.path.abspath(state["audio_filename"])
    segments = whisper_to_subtitle_segments(audio_path)
    logger.info(f"Subtitles generated for {len(segments)} segments.")

    logger.info(f"Adding subtitles to the video.")
    final, subtitles_clip = add_subtitles(
        final, segments=segments, script_fallback=full_script
    )

    os.makedirs(project_dir, exist_ok=True)
    out_path = os.path.abspath(os.path.join(project_dir, f"{slug}.mp4"))
    logger.info(f"Saving the video to {out_path}.")

    final.write_videofile(
        out_path,
        fps=30,
        codec="libx264",
        audio_codec="aac",
        logger=None,
    )
    logger.info("Video assembly completed. Saved to {}", out_path)

    # Close clips after write is fully done to avoid empty/corrupt file on Windows
    for clip in [audio, video, final, subtitles_clip, thumbnail_clip]:
        if clip is not None:
            try:
                clip.close()
            except Exception:
                pass

    return state
