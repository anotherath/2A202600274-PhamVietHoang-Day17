"""LangGraph state definition for the multi-memory agent."""
from typing import TypedDict, List, Dict, Any


class MemoryState(TypedDict):
    """State passed between LangGraph nodes.

    Fields:
        messages: Conversation history (all turns).
        user_input: Current user message.
        response: Assistant response to generate.
        user_profile: Retrieved profile facts.
        episodes: Retrieved episodic memories.
        semantic_hits: Retrieved semantic documents.
        memory_budget: Max tokens allowed for memory in prompt.
        extracted_facts: Facts extracted from user input (for saving).
        should_save_episode: Whether to save an episode this turn.
    """

    messages: List[Dict[str, str]]
    user_input: str
    response: str
    user_profile: Dict[str, Any]
    episodes: List[Dict[str, Any]]
    semantic_hits: List[str]
    memory_budget: int
    extracted_facts: Dict[str, Any]
    should_save_episode: bool
