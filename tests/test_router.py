
from agent.router import allowed_tool_names, is_ticket_request, requires_tools


def test_greeting_does_not_require_tools():
    assert requires_tools("Hello") is False


def test_introduction_does_not_require_tools():
    assert requires_tools("Introduce yourself and explain what you can do") is False


def test_thanks_does_not_require_tools():
    assert requires_tools("Thank you") is False


def test_how_are_you_does_not_require_tools():
    assert requires_tools("How are you?") is False


def test_sql_injection_requires_tools():
    assert requires_tools("What is SQL Injection?") is True


def test_owasp_requires_tools():
    assert requires_tools("Explain OWASP Top 10") is True

def test_normal_owasp_question_cannot_create_ticket():
    assert allowed_tool_names(
        "Explain OWASP Top 10:2025 A05 Injection"
    ) == ["search_corpus"]


def test_explicit_ticket_request_allows_ticket_tool():
    assert is_ticket_request("Create a ServiceDesk ticket")
    assert allowed_tool_names("Create a ServiceDesk ticket") == [
        "search_corpus",
        "create_ticket",
    ]


def test_ticket_word_alone_does_not_allow_creation():
    assert not is_ticket_request(
        "Explain what a security ticket is"
    )


def test_sql_injection_does_not_allow_ticket_creation():
    assert allowed_tool_names("What is SQL Injection?") == [
        "search_corpus"
    ]