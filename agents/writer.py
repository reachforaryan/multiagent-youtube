from langchain_openai import ChatOpenAI
from logger import logger
from schemas.idea import SelectedIdea
from settings import settings
from state import AgentState
from prompts.script_writer import SCRIPT_WRITING_PROMPT

writer_llm = ChatOpenAI(
    api_key=settings.OPENAI_API_KEY,
    temperature=0,
    model=settings.OPENAI_MODEL,
).with_structured_output(
    SelectedIdea,
    method="function_calling",
)


def write_script(state: AgentState) -> AgentState:
    """Select the best idea and write a YouTube Shorts script into state.

    Args:
        state: Current agent state containing the list of ideas.

    Returns:
        Updated agent state with "selected_idea" populated (title, opening, development, closing).
    """
    valid_output_format: str = """
    {
      "title": "idea_title",
      "opening": "idea_opening",
      "development": "idea_development",
      "closing": "idea_closing",
    }
    """
    ideas: list = state["ideas"]

    prompt: str = SCRIPT_WRITING_PROMPT.format(
        ideas=ideas, valid_output=valid_output_format
    )

    selected_result: SelectedIdea = writer_llm.invoke(prompt)

    state["selected_idea"] = {
        "title": selected_result.title,
        "opening": selected_result.opening,
        "development": selected_result.development,
        "closing": selected_result.closing,
    }
    logger.info("Script written for idea: {}", selected_result.title)

    return state
