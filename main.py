import os

from logger import logger
from state import AgentState
from graph import create_graph

if __name__ == "__main__":
    # Log which API keys are configured (do not log values)
    logger.info(
        "OpenAI API key: {}",
        "configured" if os.environ.get("OPENAI_API_KEY") else "not set",
    )
    logger.info(
        "OpenAI model: {}",
        os.environ.get("OPENAI_MODEL", "not set"),
    )
    logger.info(
        "ElevenLabs API key: {}",
        "configured" if os.environ.get("ELEVENLABS_API_KEY") else "not set",
    )

    state: AgentState = AgentState(
        topic="The importance of verifying facts before sharing them on social media",
        ideas=[],
        selected_idea=None,
        project_dir="",
        video_output_filename="",
    )

    app = create_graph()

    result: AgentState = app.invoke(state)

    logger.info(
        "Pipeline finished. {} scenes.",
        len(result.get("video_scenes", [])),
    )

    logger.info("Final SEO: {}", result.get("seo", {}))
