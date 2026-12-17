
from unittest.mock import Mock

from rag.owasp import detect_owasp_category, search_owasp


def test_detect_all_ten_categories():
    for number in range(1, 11):
        query = f"Explain OWASP A{number:02}:2025"
        expected = f"owasp_top10_2025_a{number:02}"
        assert detect_owasp_category(query) == expected


def test_search_uses_exact_doc_id():
    adapter = Mock()
    search_owasp(adapter, "Explain OWASP A05:2025 Injection", top_k=5)

    assert adapter.search.call_count == 2

    adapter.search.assert_any_call(
        query="Explain OWASP A05:2025 Injection",
        top_k=5,
        doc_id="owasp_top10_2025_a05",
    )

    adapter.search.assert_any_call(
        query=(
            "Explain OWASP A05:2025 Injection "
            "Example attack scenarios SQL Injection "
            "HQL Injection OS Command Injection"
        ),
        top_k=3,
        doc_id="owasp_top10_2025_a05",
    )


def test_search_without_category_uses_general_search():
    adapter = Mock()
    search_owasp(adapter, "Explain cybersecurity risks", top_k=5)

    adapter.search.assert_called_once_with(
        "Explain cybersecurity risks",
        top_k=5,
    )
