import pytest

from app.rag.prompts import QUERY_TEMPLATE, SYSTEM_PROMPT


def test_system_prompt_exists():
    assert len(SYSTEM_PROMPT) > 50
    assert "Ledger" in SYSTEM_PROMPT


def test_query_template_has_placeholders():
    assert "{context}" in QUERY_TEMPLATE
    assert "{question}" in QUERY_TEMPLATE


def test_query_template_formatting():
    formatted = QUERY_TEMPLATE.format(
        context="Some context here",
        question="What is happening?",
    )
    assert "Some context here" in formatted
    assert "What is happening?" in formatted
