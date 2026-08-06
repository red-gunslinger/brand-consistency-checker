"""LLM-based tone and voice judgement.

The rule-based checks in ``rules.py`` catch mechanical violations: banned
words, terminology substitutions, and so on. They cannot tell whether a
document *sounds* like the brand — whether the tone is friendly, the voice
is confident without overpromising, the sentences are plain rather than
jargon-heavy. That subjective judgement is what this module is for.

It calls Claude, gives it the style guide's tone description plus the
document text, and asks it to assess how well the writing matches the
brand voice, returning a structured ``ToneJudgement``.

The API key is read from the ``ANTHROPIC_API_KEY`` environment variable.
If the key is missing, the ``anthropic`` package isn't installed, or the
request fails for any reason, ``judge_tone`` returns a ``ToneJudgement``
carrying an error message instead of raising — so ``checker.py`` keeps
working and simply reports that the tone check couldn't run.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field


# We default to Claude Opus 4.8 (model id "claude-opus-4-8"), Anthropic's
# most capable Opus-tier model.
DEFAULT_MODEL = "claude-opus-4-8"

# Give Claude room for a little adaptive thinking plus the JSON verdict.
# This stays well under the SDK's non-streaming timeout guidance.
MAX_TOKENS = 4096

# JSON Schema for the structured response. It mirrors the fields of
# ``ToneJudgement`` that Claude fills in (score / summary / issues).
# Note: structured outputs don't support numeric range constraints, so the
# 1-10 bound for ``score`` is described in the prompt instead of the schema.
TONE_SCHEMA = {
    "type": "object",
    "properties": {
        "score": {
            "type": "integer",
            "description": "Overall tone/voice alignment, from 1 (poor) to 10 (excellent).",
        },
        "summary": {
            "type": "string",
            "description": "A one- or two-sentence overall verdict.",
        },
        "issues": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Specific tone/voice problems, each a short phrase.",
        },
    },
    "required": ["score", "summary", "issues"],
    "additionalProperties": False,
}


@dataclass
class ToneJudgement:
    """The LLM's assessment of how well the document matches the brand voice.

    Attributes:
        score: A 1-10 rating of overall tone/voice alignment (None if no
            rating is available, e.g. when the call failed).
        summary: A one- or two-sentence overall verdict. When something
            goes wrong this holds a human-readable explanation.
        issues: Specific tone/voice problems the model noticed, each as a
            short human-readable string.
        is_stub: Retained from the earlier stubbed version. Always False
            now that the real call is implemented.
        error: A non-empty message when the judgement could not be produced
            (missing key, network/API failure, unparseable response). Empty
            on success. ``checker.py`` doesn't need to read this — the same
            message is mirrored into ``summary`` for display — but it's here
            for callers that want to detect failure programmatically.
    """

    score: int | None = None
    summary: str = ""
    issues: list[str] = field(default_factory=list)
    is_stub: bool = False
    error: str = ""


def _error_judgement(message: str) -> ToneJudgement:
    """Build a ToneJudgement representing a failed/unavailable check.

    The message is placed in both ``error`` (for programmatic checks) and
    ``summary`` (so the existing report in ``checker.py`` displays it).
    """
    return ToneJudgement(score=None, summary=message, issues=[], error=message)


def _build_system_prompt(style_guide: dict) -> str:
    """Compose the system prompt from the style guide's tone description."""
    brand = style_guide.get("brand_name", "the brand")
    tone = style_guide.get("tone", "").strip()

    prompt = (
        f"You are a brand editor for {brand}. Your job is to judge how well "
        f"a document matches the brand's target tone and voice."
    )
    if tone:
        prompt += f"\n\nThe target brand voice is:\n{tone}"

    prompt += (
        "\n\nAssess ONLY tone and voice — not spelling, grammar, or specific "
        "banned words (those are checked separately). Return your assessment "
        "as JSON with:\n"
        '  - "score": an integer from 1 (poor match) to 10 (excellent match)\n'
        '  - "summary": one or two sentences giving your overall verdict\n'
        '  - "issues": a list of short, specific tone/voice problems (empty '
        "if none)."
    )
    return prompt


def judge_tone(
    text: str,
    style_guide: dict,
    model: str = DEFAULT_MODEL,
) -> ToneJudgement:
    """Judge a document's tone/voice against the style guide using Claude.

    Args:
        text: The full text of the document to evaluate.
        style_guide: The parsed style guide. The ``tone`` field describes
            the target brand voice; ``brand_name`` gives useful context.
        model: The Claude model id to use for the judgement.

    Returns:
        A ``ToneJudgement`` describing how well the text matches the brand
        voice. On any failure it returns a judgement whose ``error`` (and
        ``summary``) explain what went wrong, rather than raising.
    """
    # Nothing to evaluate — not an error, just an empty document.
    if not text.strip():
        return ToneJudgement(
            score=None,
            summary="Document contains no text to evaluate.",
            issues=[],
        )

    # 1. Require the API key from the environment.
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return _error_judgement(
            "ANTHROPIC_API_KEY is not set. Set it in your environment to "
            "enable the tone/voice check."
        )

    # Import inside the function so a missing dependency degrades gracefully
    # instead of breaking `import llm_judge` (and therefore checker.py).
    try:
        import anthropic
    except ImportError:
        return _error_judgement(
            "The 'anthropic' package is not installed. Run: pip install anthropic"
        )

    # 2 & 3. Send the tone description + document text and ask for a
    # structured JSON verdict matching TONE_SCHEMA. Adaptive thinking lets
    # Claude decide how much to reason about the voice before answering.
    try:
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model=model,
            max_tokens=MAX_TOKENS,
            thinking={"type": "adaptive"},
            system=_build_system_prompt(style_guide),
            messages=[{"role": "user", "content": text}],
            output_config={
                "format": {"type": "json_schema", "schema": TONE_SCHEMA}
            },
        )
    except anthropic.APIError as exc:
        # Covers auth errors, rate limits, connection failures, 5xx, etc.
        return _error_judgement(f"Claude API request failed: {exc}")
    except Exception as exc:  # pragma: no cover - last-resort safety net
        return _error_judgement(f"Unexpected error calling Claude: {exc}")

    # 4. Interpret the response defensively.
    if response.stop_reason == "refusal":
        return _error_judgement("Claude declined to evaluate this document.")

    # With structured outputs, the JSON lands in the first text block.
    raw = next(
        (block.text for block in response.content if block.type == "text"),
        "",
    )
    if not raw:
        return _error_judgement("Claude returned no text to parse.")

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        message = "Could not parse Claude's response as JSON"
        if response.stop_reason == "max_tokens":
            message += " (the response was cut off at max_tokens)"
        return _error_judgement(f"{message}: {exc}")

    # Map the parsed JSON onto ToneJudgement. Use .get with defaults so a
    # slightly-off response still produces a usable result rather than a crash.
    return ToneJudgement(
        score=data.get("score"),
        summary=data.get("summary", ""),
        issues=list(data.get("issues", [])),
        is_stub=False,
    )
