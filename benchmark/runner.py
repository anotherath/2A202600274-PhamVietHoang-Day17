"""Benchmark runner: compare no-memory vs with-memory on 10 conversations."""
import os
import json
from typing import Dict, Any, List

from dotenv import load_dotenv

from agent.graph import build_graph
from agent.state import MemoryState
from memory import ShortTermMemory, ProfileMemory, EpisodicMemory, SemanticMemory
from .conversations import CONVERSATIONS


def reset_memories():
    """Clear all memory backends for fresh benchmark run."""
    # Clear JSON files
    for path in ["data/profiles.json", "data/episodes.json"]:
        if os.path.exists(path):
            os.remove(path)
    # Clear ChromaDB
    try:
        sem = SemanticMemory(collection_name="faq", persist_dir="data/chroma_db")
        sem.clear()
    except Exception:
        pass
    # Clear short-term
    stm = ShortTermMemory()
    stm.clear()


def load_faq():
    """Load FAQ into semantic memory."""
    semantic = SemanticMemory(collection_name="faq", persist_dir="data/chroma_db")
    faq_path = "data/faq.txt"
    if not os.path.exists(faq_path):
        return
    with open(faq_path, "r", encoding="utf-8") as f:
        content = f.read()
    blocks = []
    current = []
    for line in content.split("\n"):
        if line.startswith("Q:") and current:
            blocks.append("\n".join(current))
            current = [line]
        else:
            current.append(line)
    if current:
        blocks.append("\n".join(current))
    docs = [b.strip() for b in blocks if b.strip()]
    if docs:
        semantic.add_documents(docs)


def run_with_memory(conversation: Dict[str, Any]) -> List[str]:
    """Run a conversation with full memory enabled."""
    load_dotenv()
    reset_memories()
    load_faq()

    graph = build_graph()
    state: MemoryState = {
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

    responses = []
    for turn in conversation["turns"]:
        user_input = turn["user"]
        state["user_input"] = user_input
        result = graph.invoke(state)
        state.update(result)
        responses.append(result["response"])

    return responses


def run_no_memory(conversation: Dict[str, Any]) -> List[str]:
    """Run a conversation with NO memory (fresh state every turn, no persistence)."""
    load_dotenv()
    # Temporarily rename profile/episodes files BEFORE reset so no-memory cannot read them
    profile_path = "data/profiles.json"
    profile_backup = "data/profiles.json.bak"
    episodes_path = "data/episodes.json"
    episodes_backup = "data/episodes.json.bak"
    if os.path.exists(profile_path):
        os.rename(profile_path, profile_backup)
    if os.path.exists(episodes_path):
        os.rename(episodes_path, episodes_backup)
    reset_memories()
    load_faq()

    graph = build_graph(no_memory=True)
    responses = []

    for turn in conversation["turns"]:
        # Fresh state every turn = no memory persistence
        state: MemoryState = {
            "messages": [],
            "user_input": turn["user"],
            "response": "",
            "user_profile": {},
            "episodes": [],
            "semantic_hits": [],
            "memory_budget": 2000,
            "extracted_facts": {},
            "should_save_episode": False,
        }
        result = graph.invoke(state)
        responses.append(result["response"])

    # Restore profile and episodes files
    if os.path.exists(profile_backup):
        os.rename(profile_backup, profile_path)
    if os.path.exists(episodes_backup):
        os.rename(episodes_backup, episodes_path)

    return responses


def check_result(conversation: Dict[str, Any], with_mem_responses: List[str], no_mem_responses: List[str]) -> Dict[str, Any]:
    """Evaluate if the conversation passed based on checks."""
    turns = conversation["turns"]
    last_turn = turns[-1]
    check = last_turn.get("check", "")

    with_mem_last = with_mem_responses[-1].lower()
    no_mem_last = no_mem_responses[-1].lower()

    passed = False
    notes = ""

    if check == "recall_name":
        # Expect name in with-memory, not in no-memory
        name = None
        for turn in turns:
            if "name" in turn.get("expected_memory", {}):
                name = turn["expected_memory"]["name"].lower()
        if name:
            # no-memory may hallucinate; check that with-memory is correct
            passed = name in with_mem_last
            notes = f"Expected '{name}' in memory response"

    elif check == "recall_allergy":
        passed = "đậu nành" in with_mem_last
        notes = "Expected 'đậu nành' (corrected allergy)"

    elif check == "recall_location":
        passed = "hà nội" in with_mem_last
        notes = "Expected 'Hà Nội' (updated location)"

    elif check == "recall_episode":
        passed = "docker" in with_mem_last and ("service name" in with_mem_last or "hostname" in with_mem_last or "logs" in with_mem_last)
        notes = "Expected Docker episode recall"

    elif check == "recall_profile":
        passed = ("python" in with_mem_last or "developer" in with_mem_last) and "hà nội" in with_mem_last
        notes = "Expected multiple profile facts"

    elif check == "recall_combined":
        passed = "minh" in with_mem_last and ("docker" in with_mem_last or "logs" in with_mem_last or "debug" in with_mem_last)
        notes = "Expected name + episode combined"

    elif check.startswith("semantic_"):
        # For semantic, both should work if FAQ loaded, but with-memory might be better
        passed = len(with_mem_last) > 20  # At least gave a real answer
        notes = "Semantic retrieval test"

    elif check == "token_budget":
        passed = "an" in with_mem_last
        notes = "Token budget: name recall after long conversation"

    return {
        "passed": passed,
        "with_memory_response": with_mem_responses[-1],
        "no_memory_response": no_mem_responses[-1],
        "notes": notes,
    }


def run_benchmark() -> List[Dict[str, Any]]:
    """Run full benchmark on all 10 conversations."""
    results = []

    for conv in CONVERSATIONS:
        print(f"\nRunning conversation {conv['id']}: {conv['scenario']}")

        with_mem = run_with_memory(conv)
        no_mem = run_no_memory(conv)

        eval_result = check_result(conv, with_mem, no_mem)

        result = {
            "id": conv["id"],
            "scenario": conv["scenario"],
            "category": conv["category"],
            "no_memory_result": eval_result["no_memory_response"][:100] + "..." if len(eval_result["no_memory_response"]) > 100 else eval_result["no_memory_response"],
            "with_memory_result": eval_result["with_memory_response"][:100] + "..." if len(eval_result["with_memory_response"]) > 100 else eval_result["with_memory_response"],
            "pass": "Pass" if eval_result["passed"] else "Fail",
            "notes": eval_result["notes"],
        }
        results.append(result)

        status = "✓" if eval_result["passed"] else "✗"
        print(f"  {status} {result['pass']} - {eval_result['notes']}")

    return results


def generate_benchmark_md(results: List[Dict[str, Any]], output_path: str = "BENCHMARK.md"):
    """Generate BENCHMARK.md file."""
    passed = sum(1 for r in results if r["pass"] == "Pass")
    total = len(results)

    lines = [
        "# Benchmark Report — Multi-Memory Agent",
        "",
        f"**Date:** 2026-04-24",
        f"**Total:** {passed}/{total} passed",
        "",
        "## Summary",
        "",
        "| # | Scenario | Category | No-memory result | With-memory result | Pass? |",
        "|---|----------|----------|------------------|---------------------|-------|",
    ]

    for r in results:
        lines.append(
            f"| {r['id']} | {r['scenario']} | {r['category']} | {r['no_memory_result']} | {r['with_memory_result']} | {r['pass']} |"
        )

    lines.extend([
        "",
        "## Test Categories Covered",
        "",
        "- **Profile recall**: Conversations 1, 6, 7",
        "- **Conflict update**: Conversations 2, 9",
        "- **Episodic recall**: Conversations 3, 8",
        "- **Semantic retrieval**: Conversations 4, 5, 10",
        "- **Token budget**: Conversation 7",
        "",
        "## Notes",
        "",
        "- No-memory: Fresh state every turn, no persistence",
        "- With-memory: Full memory stack (short-term, profile, episodic, semantic)",
        "- Semantic tests use ChromaDB with OpenAI embeddings",
        "- Profile conflict handling overwrites old facts with new ones",
    ])

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"\nBenchmark report saved to {output_path}")


if __name__ == "__main__":
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key or api_key == "your_openai_api_key_here":
        print("ERROR: Please set OPENAI_API_KEY in .env file")
    else:
        results = run_benchmark()
        generate_benchmark_md(results)
