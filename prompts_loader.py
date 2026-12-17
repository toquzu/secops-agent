
"""Load the versioned system prompt."""

from pathlib import Path

PROMPT_PATH = Path("prompts/system_prompt.v2.md")


def load_system_prompt() -> str:
    if not PROMPT_PATH.exists():
        raise FileNotFoundError(
            f"System prompt not found: {PROMPT_PATH}"
        )

    prompt = PROMPT_PATH.read_text(encoding="utf-8").strip()

    if not prompt:
        raise ValueError("System prompt is empty.")

    return prompt
