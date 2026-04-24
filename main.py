"""Entry point for the Multi-Memory Agent."""
import os
from dotenv import load_dotenv

from agent.graph import build_graph
from agent.state import MemoryState
from memory import SemanticMemory


def load_faq_to_semantic():
    """Load FAQ data into semantic memory on first run."""
    semantic = SemanticMemory(collection_name="faq", persist_dir="data/chroma_db")
    existing = semantic.get_all()
    if existing:
        print(f"[Semantic] Already loaded {len(existing)} documents.")
        return

    faq_path = "data/faq.txt"
    if not os.path.exists(faq_path):
        print(f"[Semantic] FAQ file not found at {faq_path}")
        return

    with open(faq_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Split by Q: blocks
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

    # Add non-empty blocks
    docs = [b.strip() for b in blocks if b.strip()]
    if docs:
        semantic.add_documents(docs)
        print(f"[Semantic] Loaded {len(docs)} FAQ documents.")


def chat():
    """Interactive chat loop."""
    load_dotenv()

    # Check API key
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key or api_key == "your_openai_api_key_here":
        print("ERROR: Please set OPENAI_API_KEY in .env file")
        return

    # Load FAQ
    load_faq_to_semantic()

    # Build graph
    graph = build_graph()

    print("=" * 50)
    print("Multi-Memory Agent (LangGraph)")
    print("Type 'exit' to quit, 'clear' to clear memory")
    print("=" * 50)

    # Conversation state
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

    while True:
        user_input = input("\nYou: ").strip()
        if not user_input:
            continue
        if user_input.lower() == "exit":
            print("Goodbye!")
            break
        if user_input.lower() == "clear":
            from memory import ShortTermMemory
            stm = ShortTermMemory()
            stm.clear()
            state["messages"] = []
            print("[Memory cleared]")
            continue

        # Update state with user input
        state["user_input"] = user_input

        # Run graph
        result = graph.invoke(state)

        # Update state for next turn
        state.update(result)

        # Print response
        print(f"Agent: {result['response']}")

        # Debug info
        if result.get("extracted_facts"):
            print(f"  [Facts extracted: {result['extracted_facts']}]")
        if result.get("should_save_episode"):
            print(f"  [Episode saved]")


if __name__ == "__main__":
    chat()
