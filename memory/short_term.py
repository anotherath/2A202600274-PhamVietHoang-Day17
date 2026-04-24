"""Short-term memory: sliding window of recent messages."""
from collections import deque
from typing import List, Dict, Any


class ShortTermMemory:
    """Stores recent conversation turns in a sliding window."""

    def __init__(self, max_turns: int = 10):
        self.max_turns = max_turns
        self.messages: deque = deque(maxlen=max_turns * 2)  # user + assistant per turn

    def add(self, role: str, content: str) -> None:
        """Add a message to short-term memory."""
        self.messages.append({"role": role, "content": content})

    def get_recent(self, n: int = None) -> List[Dict[str, str]]:
        """Get the n most recent messages (default: all)."""
        msgs = list(self.messages)
        if n is None:
            return msgs
        return msgs[-n:]

    def clear(self) -> None:
        """Clear all short-term memory."""
        self.messages.clear()

    def to_prompt_section(self, max_messages: int = 10) -> str:
        """Format recent messages for prompt injection."""
        msgs = self.get_recent(max_messages)
        if not msgs:
            return "(No recent conversation)"
        lines = []
        for m in msgs:
            role_label = "User" if m["role"] == "user" else "Assistant"
            lines.append(f"{role_label}: {m['content']}")
        return "\n".join(lines)
