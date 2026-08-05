"""Deterministic, rule-based brand consistency checks.

These checks are the "objective" half of the checker: given the text of a
document and a style guide, they find exact, mechanical violations —
banned words/phrases and terminology that should be substituted. They do
NOT make judgement calls about tone or voice (that is the LLM judge's job
in ``llm_judge.py``).

Everything here is pure Python with no external dependencies, which makes
it fast, free to run, and easy to unit test (see ``tests/test_rules.py``).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass


# --- Data structures --------------------------------------------------------


@dataclass
class Finding:
    """A single rule violation found in the document.

    Attributes:
        kind: The category of rule that fired, e.g. "banned_word",
            "banned_phrase", or "terminology".
        matched_text: The exact text from the document that triggered it.
        message: A human-readable explanation of what is wrong.
        suggestion: What to use instead (empty string if there is no
            specific replacement, as with a plain banned word).
        context: A short snippet of surrounding text so the reader can
            locate the issue.
    """

    kind: str
    matched_text: str
    message: str
    suggestion: str = ""
    context: str = ""


# --- Style guide loading ----------------------------------------------------


def load_style_guide(path: str) -> dict:
    """Load and return the style guide JSON as a dictionary.

    We keep this tiny helper separate so tests and the main script share
    exactly one way of reading the style guide.
    """
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# --- Helpers ----------------------------------------------------------------


def _make_context(text: str, start: int, end: int, window: int = 40) -> str:
    """Return a snippet of ``text`` around the match [start:end).

    A little context on each side makes findings much easier to act on.
    Leading/trailing ellipses show that the snippet was clipped.
    """
    left = max(0, start - window)
    right = min(len(text), end + window)
    snippet = text[left:right].replace("\n", " ").strip()
    prefix = "..." if left > 0 else ""
    suffix = "..." if right < len(text) else ""
    return f"{prefix}{snippet}{suffix}"


def _find_all(pattern: re.Pattern, text: str):
    """Yield (matched_text, start, end) for every match of ``pattern``."""
    for match in pattern.finditer(text):
        yield match.group(0), match.start(), match.end()


# --- Individual checks ------------------------------------------------------


def check_banned_words(text: str, style_guide: dict) -> list[Finding]:
    """Flag any banned words that appear in the text.

    Matching is case-insensitive and uses word boundaries so that, for
    example, banning "utilize" does not also flag "utilized" only when we
    intend a whole-word match. (We match the exact word here; add stems to
    the style guide if you want to catch variants.)
    """
    findings: list[Finding] = []
    for word in style_guide.get("banned_words", []):
        # \b ... \b = whole-word match; re.escape keeps special characters literal.
        pattern = re.compile(rf"\b{re.escape(word)}\b", re.IGNORECASE)
        for matched, start, end in _find_all(pattern, text):
            findings.append(
                Finding(
                    kind="banned_word",
                    matched_text=matched,
                    message=f'Banned word "{word}".',
                    context=_make_context(text, start, end),
                )
            )
    return findings


def check_banned_phrases(text: str, style_guide: dict) -> list[Finding]:
    """Flag any banned multi-word phrases that appear in the text.

    Phrases are matched allowing flexible whitespace between words, so a
    line break or double space in the document still matches.
    """
    findings: list[Finding] = []
    for phrase in style_guide.get("banned_phrases", []):
        # Split the phrase into words and rejoin with \s+ so any run of
        # whitespace (including newlines) between the words still matches.
        words = phrase.split()
        pattern = re.compile(
            r"\b" + r"\s+".join(re.escape(w) for w in words) + r"\b",
            re.IGNORECASE,
        )
        for matched, start, end in _find_all(pattern, text):
            findings.append(
                Finding(
                    kind="banned_phrase",
                    matched_text=matched,
                    message=f'Banned phrase "{phrase}".',
                    context=_make_context(text, start, end),
                )
            )
    return findings


def check_terminology(text: str, style_guide: dict) -> list[Finding]:
    """Flag terms that should be substituted for the preferred wording.

    Each terminology rule is an object with ``avoid``, ``prefer``, and an
    optional ``reason``. We surface the preferred term as the suggestion so
    the writer knows exactly what to change it to.
    """
    findings: list[Finding] = []
    for rule in style_guide.get("terminology", []):
        avoid = rule["avoid"]
        prefer = rule["prefer"]
        reason = rule.get("reason", "")

        words = avoid.split()
        pattern = re.compile(
            r"\b" + r"\s+".join(re.escape(w) for w in words) + r"\b",
            re.IGNORECASE,
        )
        for matched, start, end in _find_all(pattern, text):
            message = f'Use "{prefer}" instead of "{avoid}".'
            if reason:
                message += f" ({reason})"
            findings.append(
                Finding(
                    kind="terminology",
                    matched_text=matched,
                    message=message,
                    suggestion=prefer,
                    context=_make_context(text, start, end),
                )
            )
    return findings


# --- Public entry point -----------------------------------------------------


def run_rule_checks(text: str, style_guide: dict) -> list[Finding]:
    """Run every rule-based check and return all findings together.

    This is the single function ``checker.py`` calls. Ordering the results
    by their position in the document would be a nice enhancement, but the
    matched text and context are usually enough to locate each issue.
    """
    findings: list[Finding] = []
    findings.extend(check_banned_words(text, style_guide))
    findings.extend(check_banned_phrases(text, style_guide))
    findings.extend(check_terminology(text, style_guide))
    return findings
