from langchain_core.tools import Tool
from langchain_community.tools import DuckDuckGoSearchRun

from logger import logger

duckduckgo_search = DuckDuckGoSearchRun()


def _search_run(query: str) -> str:
    """Run DuckDuckGo search and log API invocation."""
    truncated = (query[:50] + "...") if len(query) > 50 else query
    logger.info("Search API invoked. Query: {}", truncated)
    return duckduckgo_search.run(query)


search_tool = Tool(
    name="duckduckgo_search",
    func=_search_run,
    description=(
        "Search the web using DuckDuckGo. "
        "Useful for fact-checking, verifying claims, statistics, "
        "definitions, and real-world information."
    ),
)
