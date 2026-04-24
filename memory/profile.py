"""Long-term profile memory: JSON-based KV store for user facts."""
import json
import os
from typing import Dict, Any, Optional


class ProfileMemory:
    """Stores user profile facts as key-value pairs in a JSON file.

    Conflict handling: new facts overwrite old facts with the same key.
    """

    def __init__(self, filepath: str = "data/profiles.json"):
        self.filepath = filepath
        self.profile: Dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Load profile from disk."""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    self.profile = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.profile = {}
        else:
            self.profile = {}

    def _save(self) -> None:
        """Save profile to disk."""
        os.makedirs(os.path.dirname(self.filepath), exist_ok=True)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.profile, f, ensure_ascii=False, indent=2)

    def get(self, key: str, default: Any = None) -> Any:
        """Get a profile fact."""
        return self.profile.get(key, default)

    def get_all(self) -> Dict[str, Any]:
        """Get all profile facts."""
        return dict(self.profile)

    def update(self, facts: Dict[str, Any]) -> None:
        """Update profile with new facts. Overwrites existing keys."""
        self.profile.update(facts)
        self._save()

    def delete(self, key: str) -> bool:
        """Delete a profile fact."""
        if key in self.profile:
            del self.profile[key]
            self._save()
            return True
        return False

    def reload(self) -> None:
        """Reload profile from disk."""
        self._load()

    def to_prompt_section(self) -> str:
        """Format profile for prompt injection."""
        self.reload()  # Ensure fresh data
        if not self.profile:
            return "(No user profile known)"
        lines = ["User Profile:"]
        for k, v in self.profile.items():
            lines.append(f"  - {k}: {v}")
        return "\n".join(lines)
