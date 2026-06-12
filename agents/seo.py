from langchain_openai import ChatOpenAI
from logger import logger
from schemas.seo import SEOResult
from settings import settings
from prompts.seo_strategist import SEO_STRATEGIST_PROMPT
from state import AgentState

seo_strategist_llm = ChatOpenAI(
    api_key=settings.OPENAI_API_KEY,
    temperature=0.3,
    model=settings.OPENAI_MODEL,
).with_structured_output(
    SEOResult,
    method="function_calling",
)


def generate_seo(state: AgentState) -> AgentState:
    """Generate SEO for the video and store it in state.

    Args:
        state: Current agent state with selected_idea (title, opening, development, closing).

    Returns:
        Updated agent state with "seo" populated (title, description, hashtags, keywords, hook_line, cta_line, seo_score, optimization_notes).
    """
    opening: str = state["selected_idea"]["opening"]
    development: str = state["selected_idea"]["development"]
    closing: str = state["selected_idea"]["closing"]
    valid_output: str = """
    {
        "title": "This Job Could Disappear in 2 Years",
        "description": "This job might not exist much longer.\nAI is already replacing tasks in design, customer support, and even coding faster than most people expect.\nFollow for more tech insights.",
        "hashtags": [
            "#AI",
            "#ArtificialIntelligence",
            "#FutureOfWork",
            "#TechTrends",
            "#Automation",
            "#Jobs",
            "#CareerAdvice",
            "#YouTubeShorts"
        ],
        "keywords": [
            "AI replacing jobs",
            "future of work",
            "automation jobs",
            "artificial intelligence impact",
            "jobs at risk due to AI",
            "AI and careers"
        ],
        "hook_line": "This job might disappear in the next 2 years.",
        "cta_line": "Follow for more tech insights.",
        "seo_score": 0.87,
        "optimization_notes": {
            "title_rationale": "The title is short, curiosity-driven, and time-bound, which increases CTR while remaining accurate.",
            "hashtag_strategy": "Mixes high-reach AI hashtags with niche career-focused tags to improve discoverability.",
            "improvement_opportunities": "Could test an alternative title mentioning a specific profession for higher specificity."
        }
    }
    """
    prompt: str = SEO_STRATEGIST_PROMPT.format(
        topic=state["topic"],
        selected_idea=state["selected_idea"],
        language="english",
        duration=30,
        opening=opening,
        development=development,
        closing=closing,
        valid_output=valid_output,
    )

    seo_result: SEOResult = seo_strategist_llm.invoke(prompt)

    state["seo"] = {
        "title": seo_result.title,
        "description": seo_result.description,
        "hashtags": seo_result.hashtags,
        "keywords": seo_result.keywords,
        "hook_line": seo_result.hook_line,
        "cta_line": seo_result.cta_line,
        "seo_score": seo_result.seo_score,
        "optimization_notes": seo_result.optimization_notes,
    }
    logger.info("SEO generated for video: {}", seo_result.title)

    return state


def should_rewrite_seo(state: AgentState) -> str:
    """Decide whether to rewrite the SEO based on SEO score.

    Args:
        state: Current agent state with "seo" containing seo_score.

    Returns:
        "rewrite" if seo_score < 0.8, otherwise "exit".
    """
    if state["seo"]["seo_score"] < 0.8:
        logger.warning("SEO below threshold; triggering rewrite")
        return "rewrite"

    return "exit"
