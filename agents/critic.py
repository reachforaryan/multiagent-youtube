from langchain_openai import ChatOpenAI
from logger import logger
from schemas.check import QualityCheck
from settings import settings
from prompts.script_validation import SCRIPT_VALIDATION_PROMPT
from state import AgentState
from tools.search import search_tool

validator_llm = ChatOpenAI(
    api_key=settings.OPENAI_API_KEY,
    temperature=0,
    model=settings.OPENAI_MODEL,
)
validator_llm = validator_llm.bind_tools([search_tool])
validator_llm = validator_llm.with_structured_output(
    QualityCheck,
    method="function_calling",
)


def validate_script(state: AgentState) -> AgentState:
    """Validate the selected script and store quality check results in state.

    Args:
        state: Current agent state with selected_idea (title, opening, development, closing).

    Returns:
        Updated agent state with "validation" (grade, issues, summary).
    """
    title: str = state["selected_idea"]["title"]
    opening: str = state["selected_idea"]["opening"]
    development: str = state["selected_idea"]["development"]
    closing: str = state["selected_idea"]["closing"]
    valid_output: str = """
    {
      "score": number between 0 and 1,
      "issues": [
        {
          "category": "Clarity | Hook | Fluency | Shorts Fit | Factual Accuracy | Veracity | CTA",
          "description": "Clear explanation of the problem found",
          "severity": "low | medium | high"
        }
      ],
      "summary": "A brief overall assessment explaining the score"
    }
    """

    prompt: str = SCRIPT_VALIDATION_PROMPT.format(
        selected_topic=title,
        opening=opening,
        development=development,
        closing=closing,
        valid_output=valid_output,
    )

    quality_check: QualityCheck = validator_llm.invoke(prompt)

    state["validation"] = {
        "validation_grade": quality_check.score,
        "validation_issues": quality_check.issues,
        "validation_summary": quality_check.summary,
    }
    logger.info(
        "Validation completed. Score: {}. {} issue(s).",
        quality_check.score,
        len(quality_check.issues),
    )

    return state


def should_rewrite_script(state: AgentState) -> str:
    """Decide whether to rewrite the script based on validation grade.

    Args:
        state: Current agent state with "validation" containing validation_grade.

    Returns:
        "rewrite" if grade < 0.8, otherwise "exit".
    """
    if state["validation"]["validation_grade"] < 0.8:
        logger.warning("Script below threshold; triggering rewrite")
        return "rewrite"
    return "exit"
