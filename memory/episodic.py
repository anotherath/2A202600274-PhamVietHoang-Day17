"""Episodic memory: JSON list store for past task experiences."""
import json
import os
from datetime import datetime
from typing import List, Dict, Any


class EpisodicMemory:
    """Stores episodes (past experiences/tasks with outcomes) as a JSON list.

    Each episode: {timestamp, task, outcome, lesson}
    """

    def __init__(self, filepath: str = "data/episodes.json", max_episodes: int = 50):
        self.filepath = filepath
        self.max_episodes = max_episodes
        self.episodes: List[Dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        """Load episodes from disk."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    self.episodes = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.episodes = []
        else:
            self.episodes = []

    def _save(self) -> None:
        """Save episodes to disk."""
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.episodes, f, ensure_ascii=False, indent=2)

    def add(self, task: str, outcome: str, lesson: str = "") -> None:
        """Add a new episode."""
        episode = {
            "timestamp": datetime.now().isoformat(),
            "task": task,
            "outcome": outcome,
            "lesson": lesson,
        }
        self.episodes.append(episode)
        # Trim if exceeds max
        if len(self.episodes) > self.max_episodes:
            self.episodes = self.episodes[-self.max_episodes :]
        self._save()

    def get_all(self) -> List[Dict[str, Any]]:
        """Get all episodes."""
        return list(self.episodes)

    def get_recent(self, n: int = 5) -> List[Dict[str, Any]]:
        """Get n most recent episodes."""
        return self.episodes[-n:]

    def search(self, keyword: str) -> List[Dict[str, Any]]:
        """Simple keyword search over episodes."""
        results = []
        kw = keyword.lower()
        for ep in self.episodes:
            if (
                kw in ep.get("task", "").lower()
                or kw in ep.get("outcome", "").lower()
                or kw in ep.get("lesson", "").lower()
            ):
                results.append(ep)
        return results

    def reload(self) -> None:
        """Reload episodes from disk."""
        self._load()

    def to_prompt_section(self, n: int = 3) -> str:
        """Format recent episodes for prompt injection."""
        self.reload()  # Ensure fresh data
        eps = self.get_recent(n)
        if not eps:
            return "(No past episodes recorded)"
        lines = ["Past Experiences:"]
        for ep in eps:
            lines.append(f"  - Task: {ep['task']}")
            lines.append(f"    Outcome: {ep['outcome']}")
            if ep.get("lesson"):
                lines.append(f"    Lesson: {ep['lesson']}")
        return "\n".join(lines)
