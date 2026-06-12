from state import AgentState
from langgraph.graph import StateGraph, START, END
from langgraph.graph.state import CompiledStateGraph
from agents.idea import generate_idea
from agents.writer import write_script
from agents.critic import validate_script, should_rewrite_script
from agents.voice import generate_voice
from agents.thumbnail import generate_thumbnail, image_generation_node
from agents.video import (
    scene_breakdown_agent,
    scene_image_generation_node,
    video_assembly_agent,
)
from agents.seo import generate_seo, should_rewrite_seo


def create_graph() -> CompiledStateGraph[AgentState]:
    """Build and compile the LangGraph pipeline for the YouTube Shorts workflow.

    Returns:
        CompiledStateGraph: The compiled graph ready for invocation.
    """
    graph: StateGraph[AgentState] = StateGraph(AgentState)

    graph.add_node("generate_idea", generate_idea)
    graph.add_node("write_script", write_script)
    graph.add_node("validate_script", validate_script)
    graph.add_node("generate_voice", generate_voice)
    graph.add_node("generate_thumbnail", generate_thumbnail)
    graph.add_node("image_generation", image_generation_node)
    graph.add_node("scene_breakdown_agent", scene_breakdown_agent)
    graph.add_node("scene_image_generation_node", scene_image_generation_node)
    graph.add_node("video_assembly_agent", video_assembly_agent)
    graph.add_node("generate_seo", generate_seo)

    graph.add_edge(START, "generate_idea")
    graph.add_edge("generate_idea", "write_script")
    graph.add_edge("write_script", "validate_script")
    graph.add_conditional_edges(
        "validate_script",
        should_rewrite_script,
        {
            "rewrite": "write_script",
            "exit": "generate_voice",
        },
    )
    graph.add_edge("generate_voice", "generate_thumbnail")
    graph.add_edge("generate_thumbnail", "image_generation")
    graph.add_edge("image_generation", "scene_breakdown_agent")
    graph.add_edge("scene_breakdown_agent", "scene_image_generation_node")
    graph.add_edge("scene_image_generation_node", "video_assembly_agent")
    graph.add_edge("video_assembly_agent", "generate_seo")
    graph.add_conditional_edges(
        "generate_seo",
        should_rewrite_seo,
        {
            "rewrite": "generate_seo",
            "exit": END,
        },
    )

    app: CompiledStateGraph[AgentState] = graph.compile()

    return app
