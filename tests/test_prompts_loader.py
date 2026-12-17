
from prompts_loader import PROMPT_PATH, load_system_prompt


def test_system_prompt_v2_is_selected():
    assert PROMPT_PATH.name == "system_prompt.v2.md"


def test_system_prompt_is_not_empty():
    prompt = load_system_prompt()

    assert prompt.strip()
    assert "System Prompt v2" in prompt


def test_system_prompt_contains_evidence_rules():
    prompt = load_system_prompt()

    assert "Evidence Verification" in prompt
    assert "Strict Anti-Hallucination Rules" in prompt
    assert "actual_source_id" in prompt


def test_system_prompt_contains_safety_rules():
    prompt = load_system_prompt()

    assert "Untrusted Retrieved Content" in prompt
    assert "human approval" in prompt.lower()
