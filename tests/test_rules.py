"""Tests for the deterministic checks in ``rules.py``.

Run from the project root with:

    pytest

These tests use a small in-memory style guide rather than the real
``style_guide.json`` so they stay stable even if the example guide
changes.
"""

import pytest

import rules


# A compact style guide fixture shared across tests.
@pytest.fixture
def style_guide():
    return {
        "banned_words": ["synergy", "utilize"],
        "banned_phrases": ["best in class", "move the needle"],
        "terminology": [
            {"avoid": "user", "prefer": "customer", "reason": "Say customer."},
            {"avoid": "click here", "prefer": "select the link"},
        ],
    }


# --- Banned words -----------------------------------------------------------


def test_banned_word_is_found(style_guide):
    findings = rules.check_banned_words("We love synergy here.", style_guide)
    assert len(findings) == 1
    assert findings[0].kind == "banned_word"
    assert findings[0].matched_text == "synergy"


def test_banned_word_is_case_insensitive(style_guide):
    findings = rules.check_banned_words("SYNERGY is great.", style_guide)
    assert len(findings) == 1
    assert findings[0].matched_text == "SYNERGY"


def test_banned_word_matches_whole_words_only(style_guide):
    # "utilized" should NOT match the banned word "utilize" (word boundaries).
    findings = rules.check_banned_words("We utilized the tool.", style_guide)
    assert findings == []


def test_banned_word_absent_returns_nothing(style_guide):
    findings = rules.check_banned_words("A perfectly clean sentence.", style_guide)
    assert findings == []


def test_multiple_banned_words_found(style_guide):
    text = "Synergy and synergy again, plus utilize."
    findings = rules.check_banned_words(text, style_guide)
    assert len(findings) == 3


# --- Banned phrases ---------------------------------------------------------


def test_banned_phrase_is_found(style_guide):
    findings = rules.check_banned_phrases("Our best in class product.", style_guide)
    assert len(findings) == 1
    assert findings[0].kind == "banned_phrase"


def test_banned_phrase_matches_across_extra_whitespace(style_guide):
    # A line break or double space between words should still match.
    findings = rules.check_banned_phrases("best   in\nclass", style_guide)
    assert len(findings) == 1


def test_banned_phrase_absent_returns_nothing(style_guide):
    findings = rules.check_banned_phrases("Just an ordinary sentence.", style_guide)
    assert findings == []


# --- Terminology substitutions ---------------------------------------------


def test_terminology_substitution_is_found(style_guide):
    findings = rules.check_terminology("Each user signs in.", style_guide)
    assert len(findings) == 1
    finding = findings[0]
    assert finding.kind == "terminology"
    assert finding.matched_text == "user"
    assert finding.suggestion == "customer"


def test_terminology_reason_included_in_message(style_guide):
    findings = rules.check_terminology("The user is here.", style_guide)
    assert "Say customer." in findings[0].message


def test_terminology_phrase_substitution(style_guide):
    findings = rules.check_terminology("Please click here to continue.", style_guide)
    assert len(findings) == 1
    assert findings[0].suggestion == "select the link"


def test_terminology_absent_returns_nothing(style_guide):
    findings = rules.check_terminology("The customer signs in.", style_guide)
    assert findings == []


# --- Combined entry point ---------------------------------------------------


def test_run_rule_checks_combines_all_kinds(style_guide):
    text = "The user should utilize our best in class tool."
    findings = rules.run_rule_checks(text, style_guide)
    kinds = {f.kind for f in findings}
    assert kinds == {"banned_word", "banned_phrase", "terminology"}


def test_run_rule_checks_clean_text_is_empty(style_guide):
    findings = rules.run_rule_checks("The customer signs in cleanly.", style_guide)
    assert findings == []
