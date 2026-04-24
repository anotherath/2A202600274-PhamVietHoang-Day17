"""Prompt templates for the multi-memory agent."""

SYSTEM_PROMPT = """You are a helpful assistant with memory. Use the information below to answer the user.

=== USER PROFILE ===
{profile}

=== PAST EXPERIENCES ===
{episodic}

=== RELEVANT INFORMATION ===
{semantic}

=== RECENT CONVERSATION ===
{short_term}

Instructions:
- If the user mentions personal facts (name, preferences, allergies, etc.), remember them.
- If the user corrects a previous fact, use the corrected version.
- Refer to past experiences when relevant.
- Use relevant information to answer accurately.
- Be concise and helpful.
"""

EXTRACTION_PROMPT = """Extract any personal facts from the user's message.

User message: {user_input}

Current profile: {current_profile}

Return ONLY a JSON object with key-value pairs of facts. If no new facts, return {{}}.
Examples:
- "Tôi tên Linh" -> {{"name": "Linh"}}
- "Tôi dị ứng sữa bò" -> {{"allergy": "sữa bò"}}
- "À nhầm, tôi dị ứng đậu nành" -> {{"allergy": "đậu nành"}}

JSON output:"""

EPISODE_DETECTION_PROMPT = """Determine if the user's message indicates a completed task or lesson learned that should be saved as an episode.

User message: {user_input}

Recent conversation:
{recent_conversation}

Return ONLY a JSON object:
- If yes: {{"should_save": true, "task": "...", "outcome": "...", "lesson": "..."}}
- If no: {{"should_save": false}}

JSON output:"""


def build_system_prompt(
    profile: str,
    episodic: str,
    semantic: str,
    short_term: str,
) -> str:
    """Build the full system prompt with memory sections."""
    return SYSTEM_PROMPT.format(
        profile=profile,
        episodic=episodic,
        semantic=semantic,
        short_term=short_term,
    )
