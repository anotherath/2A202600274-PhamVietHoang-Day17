"""Quick test for the multi-memory agent."""
import os
import sys
sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv
load_dotenv()

from agent.graph import build_graph
from memory import ProfileMemory, EpisodicMemory


def test_profile_extraction():
    """Test profile fact extraction and conflict handling."""
    print("=" * 50)
    print("TEST 1: Profile Extraction")
    print("=" * 50)

    graph = build_graph()

    # Clear profile
    import os as os2
    for f in ["data/profiles.json", "data/episodes.json"]:
        if os2.path.exists(f):
            os2.remove(f)

    turns = [
        "Tôi tên là Linh",
        "Tôi là developer Python",
        "Tôi dị ứng sữa bò",
    ]

    state = {
        "messages": [],
        "user_input": "",
        "response": "",
        "user_profile": {},
        "episodes": [],
        "semantic_hits": [],
        "memory_budget": 2000,
        "extracted_facts": {},
        "should_save_episode": False,
    }

    for user_input in turns:
        state["user_input"] = user_input
        result = graph.invoke(state)
        state.update(result)
        print(f"User: {user_input}")
        print(f"Agent: {result['response'][:80]}...")
        print(f"Facts: {result.get('extracted_facts')}")
        print()

    # Check profile
    pm = ProfileMemory()
    print(f"Final profile: {pm.get_all()}")
    print()


def test_conflict_update():
    """Test conflict handling: allergy update."""
    print("=" * 50)
    print("TEST 2: Conflict Update (Allergy)")
    print("=" * 50)

    graph = build_graph()

    # Clear profile
    import os as os2
    for f in ["data/profiles.json", "data/episodes.json"]:
        if os2.path.exists(f):
            os2.remove(f)

    state = {
        "messages": [],
        "user_input": "",
        "response": "",
        "user_profile": {},
        "episodes": [],
        "semantic_hits": [],
        "memory_budget": 2000,
        "extracted_facts": {},
        "should_save_episode": False,
    }

    turns = [
        "Tôi dị ứng sữa bò",
        "À nhầm, tôi dị ứng đậu nành chứ không phải sữa bò",
        "Tôi dị ứng gì?",
    ]

    for user_input in turns:
        state["user_input"] = user_input
        result = graph.invoke(state)
        state.update(result)
        print(f"User: {user_input}")
        print(f"Agent: {result['response']}")
        print(f"Facts: {result.get('extracted_facts')}")
        print()

    pm = ProfileMemory()
    print(f"Final profile: {pm.get_all()}")
    print()


def test_name_recall():
    """Test name recall after multiple turns."""
    print("=" * 50)
    print("TEST 3: Name Recall After Multiple Turns")
    print("=" * 50)

    graph = build_graph()

    # Clear profile
    import os as os2
    for f in ["data/profiles.json", "data/episodes.json"]:
        if os2.path.exists(f):
            os2.remove(f)

    state = {
        "messages": [],
        "user_input": "",
        "response": "",
        "user_profile": {},
        "episodes": [],
        "semantic_hits": [],
        "memory_budget": 2000,
        "extracted_facts": {},
        "should_save_episode": False,
    }

    turns = [
        "Tôi tên là An",
        "Hôm nay trờ đẹp nhỉ",
        "Bạn thích màu gì?",
        "Tôi thích màu xanh",
        "Docker là gì vậy?",
        "Cảm ơn bạn nhé",
        "Tên tôi là gì?",
    ]

    for user_input in turns:
        state["user_input"] = user_input
        result = graph.invoke(state)
        state.update(result)
        print(f"User: {user_input}")
        print(f"Agent: {result['response']}")
        print()


if __name__ == "__main__":
    test_profile_extraction()
    test_conflict_update()
    test_name_recall()
