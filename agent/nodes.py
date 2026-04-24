"""LangGraph nodes: retrieve_memory, call_llm, save_memory."""
import json
import os
from typing import Dict, Any

from langchain_openai import ChatOpenAI

from .state import MemoryState
from .prompts import build_system_prompt, EXTRACTION_PROMPT, EPISODE_DETECTION_PROMPT
from memory import ShortTermMemory, ProfileMemory, EpisodicMemory, SemanticMemory

# Lazy-initialized LLM
_llm = None

def _get_llm():
    global _llm
    if _llm is None:
        api_key = os.getenv("OPENAI_API_KEY", "")
        if not api_key or api_key == "your_openai_api_key_here":
            raise ValueError("OPENAI_API_KEY not set. Please set it in .env file.")
        _llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.3,
            api_key=api_key,
        )
    return _llm

# Initialize memory backends
short_term = ShortTermMemory(max_turns=10)
profile_mem = ProfileMemory(filepath="data/profiles.json")
episodic_mem = EpisodicMemory(filepath="data/episodes.json", max_episodes=50)
semantic_mem = SemanticMemory(collection_name="faq", persist_dir="data/chroma_db")


def _trim_text(text: str, max_tokens: int) -> str:
    """Trim text to fit within token budget (approximate)."""
    import tiktoken

    enc = tiktoken.encoding_for_model("gpt-4o-mini")
    tokens = enc.encode(text)
    if len(tokens) <= max_tokens:
        return text
    trimmed = enc.decode(tokens[:max_tokens])
    return trimmed + "\n...[trimmed]"


def retrieve_memory_node(state: MemoryState) -> Dict[str, Any]:
    """Retrieve memories from all backends and inject into state."""
    user_input = state["user_input"]
    budget = state.get("memory_budget", 2000)

    # Allocate budget across sections
    profile_budget = int(budget * 0.15)
    episodic_budget = int(budget * 0.25)
    semantic_budget = int(budget * 0.30)
    short_term_budget = int(budget * 0.30)

    # Retrieve from each backend
    profile_text = _trim_text(profile_mem.to_prompt_section(), profile_budget)
    episodic_text = _trim_text(episodic_mem.to_prompt_section(n=3), episodic_budget)
    semantic_text = _trim_text(
        semantic_mem.to_prompt_section(query=user_input, n_results=3), semantic_budget
    )
    short_term_text = _trim_text(
        short_term.to_prompt_section(max_messages=10), short_term_budget
    )

    return {
        "user_profile": profile_mem.get_all(),
        "episodes": episodic_mem.get_recent(3),
        "semantic_hits": semantic_mem.query(user_input, n_results=3),
        # These are used by call_llm_node
        "_profile_text": profile_text,
        "_episodic_text": episodic_text,
        "_semantic_text": semantic_text,
        "_short_term_text": short_term_text,
    }


def call_llm_node(state: MemoryState) -> Dict[str, Any]:
    """Call LLM with memory-injected prompt."""
    user_input = state["user_input"]

    # Get formatted memory sections from retrieve step
    profile_text = state.get("_profile_text", "(No profile)")
    episodic_text = state.get("_episodic_text", "(No episodes)")
    semantic_text = state.get("_semantic_text", "(No semantic hits)")
    short_term_text = state.get("_short_term_text", "(No recent conversation)")

    system_msg = build_system_prompt(
        profile=profile_text,
        episodic=episodic_text,
        semantic=semantic_text,
        short_term=short_term_text,
    )

    messages = [
        {"role": "system", "content": system_msg},
        {"role": "user", "content": user_input},
    ]

    response = _get_llm().invoke(messages)
    response_text = response.content

    # Add to short-term memory
    short_term.add("user", user_input)
    short_term.add("assistant", response_text)

    return {
        "response": response_text,
        "messages": state["messages"] + [
            {"role": "user", "content": user_input},
            {"role": "assistant", "content": response_text},
        ],
    }


def save_memory_node(state: MemoryState) -> Dict[str, Any]:
    """Extract facts, update profile, and optionally save episode."""
    user_input = state["user_input"]
    response = state["response"]

    # 1. Extract facts from user input
    extraction_prompt = EXTRACTION_PROMPT.format(
        user_input=user_input,
        current_profile=json.dumps(profile_mem.get_all(), ensure_ascii=False),
    )
    extraction_result = _get_llm().invoke(
        [
            {"role": "system", "content": "You extract facts as JSON only."},
            {"role": "user", "content": extraction_prompt},
        ]
    )

    facts = {}
    try:
        content = extraction_result.content.strip()
        # Remove markdown code fences if present
        if content.startswith("```"):
            content = content.split("\n", 1)[1].rsplit("\n```", 1)[0]
        facts = json.loads(content)
    except (json.JSONDecodeError, IndexError):
        facts = {}

    # Update profile with extracted facts (overwrites old facts = conflict handling)
    if facts:
        profile_mem.update(facts)

    # 2. Detect if we should save an episode
    recent_conv = short_term.to_prompt_section(max_messages=6)
    episode_prompt = EPISODE_DETECTION_PROMPT.format(
        user_input=user_input,
        recent_conversation=recent_conv,
    )
    episode_result = _get_llm().invoke(
        [
            {"role": "system", "content": "You detect episodes as JSON only."},
            {"role": "user", "content": episode_prompt},
        ]
    )

    should_save = False
    try:
        content = episode_result.content.strip()
        if content.startswith("```"):
            content = content.split("\n", 1)[1].rsplit("\n```", 1)[0]
        episode_data = json.loads(content)
        should_save = episode_data.get("should_save", False)
        if should_save:
            episodic_mem.add(
                task=episode_data.get("task", user_input),
                outcome=episode_data.get("outcome", response),
                lesson=episode_data.get("lesson", ""),
            )
    except (json.JSONDecodeError, IndexError):
        should_save = False

    return {
        "extracted_facts": facts,
        "should_save_episode": should_save,
    }
