
"""Request routing and tool permission rules."""

import re

CASUAL_PATTERNS = [
    r"^(hello|hi|hey)[!. ]*$",
    r"^(good morning|good afternoon|good evening)[!. ]*$",
    r"^(thank you|thanks)[!. ]*$",
    r"^(goodbye|bye)[!. ]*$",
]

CASUAL_KEYWORDS = [
    "introduce yourself",
    "what can you do",
    "who are you",
    "how are you",
    "what is your name",
]

TICKET_PATTERNS = [
    r"\bcreate\s+(a\s+)?(service\s*desk\s+)?ticket\b",
    r"\bopen\s+(a\s+)?ticket\b",
    r"\bsubmit\s+(a\s+)?ticket\b",
    r"\bfile\s+(a\s+)?ticket\b",
    r"\braise\s+(a\s+)?ticket\b",
]


def requires_tools(message: str) -> bool:
    text = message.strip().lower()

    if not text:
        return False

    for pattern in CASUAL_PATTERNS:
        if re.fullmatch(pattern, text):
            return False

    return not any(keyword in text for keyword in CASUAL_KEYWORDS)


def is_ticket_request(message: str) -> bool:
    """Return True only for an explicit ticket creation request."""
    text = message.strip().lower()
    return any(re.search(pattern, text) for pattern in TICKET_PATTERNS)


def allowed_tool_names(message: str) -> list[str]:
    """Return tools permitted for the current user request."""
    if not requires_tools(message):
        return []

    if is_ticket_request(message):
        return ["search_corpus", "create_ticket"]

    return ["search_corpus"]
