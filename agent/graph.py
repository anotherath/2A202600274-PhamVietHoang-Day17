"""Build the LangGraph for the multi-memory agent."""
from langgraph.graph import StateGraph, END

from .state import MemoryState
from .nodes import retrieve_memory_node, call_llm_node, save_memory_node


def build_graph(no_memory: bool = False):
    """Build and compile the memory agent graph.

    Flow: retrieve_memory -> call_llm -> save_memory -> END
    If no_memory=True, skip save_memory node.
    """
    workflow = StateGraph(MemoryState)

    # Add nodes
    workflow.add_node("retrieve_memory", retrieve_memory_node)
    workflow.add_node("call_llm", call_llm_node)
    if not no_memory:
        workflow.add_node("save_memory", save_memory_node)

    # Define edges
    workflow.set_entry_point("retrieve_memory")
    workflow.add_edge("retrieve_memory", "call_llm")
    if no_memory:
        workflow.add_edge("call_llm", END)
    else:
        workflow.add_edge("call_llm", "save_memory")
        workflow.add_edge("save_memory", END)

    return workflow.compile()
