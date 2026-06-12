from langchain_openai import ChatOpenAI
from logger import logger
from schemas.idea import TopicIdeas
from settings import settings
from prompts.idea_generator import IDEA_GENERATOR_PROMPT
from state import AgentState

creative_llm = ChatOpenAI(
    api_key=settings.OPENAI_API_KEY,
    temperature=0.5,
    model=settings.OPENAI_MODEL,
).with_structured_output(
    TopicIdeas,
    method="function_calling",
)


def generate_idea(state: AgentState) -> AgentState:
    """Generate YouTube video ideas from the current topic and store them in state.

    Args:
        state: Current agent state containing the topic.

    Returns:
        Updated agent state with the "ideas" field populated.
    """
    topic: str = state["topic"]
    valid_output: str = f"""
    {{
      "ideas": [
        {{
          "title": "idea_1",
          "description": "idea_1_description"
        }},
        {{
          "title": "idea_2",
          "description": "idea_2_description"
        }},
        {{
          "title": "idea_3",
          "description": "idea_3_description"
        }}
      ]
    }}
    """

    prompt: str = IDEA_GENERATOR_PROMPT.format(topic=topic, valid_output=valid_output)

    state["ideas"] = creative_llm.invoke(prompt).ideas
    logger.info("Generated {} ideas for topic.", len(state["ideas"]))

    return state
