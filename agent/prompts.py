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

EXTRACTION_PROMPT = """You are a fact extraction system. Extract personal facts from the user's message.

Rules:
- Extract ONLY clear personal facts (name, job, location, hobby, allergy, preference)
- Return a JSON object with key-value pairs
- Use these exact keys when possible: name, job, location, hobby, allergy, preference
- If user corrects a fact, return the corrected version
- If no facts found, return {{}}

User message: {user_input}

Current profile: {current_profile}

Examples:
Input: "Tôi tên là Linh"
Output: {{"name": "Linh"}}

Input: "Tôi dị ứng sữa bò"
Output: {{"allergy": "sữa bò"}}

Input: "À nhầm, tôi dị ứng đậu nành chứ không phải sữa bò"
Output: {{"allergy": "đậu nành"}}

Input: "Tôi là developer Python"
Output: {{"job": "developer Python"}}

Input: "Hôm nay trờ đẹp"
Output: {{}}

Output ONLY JSON:"""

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
