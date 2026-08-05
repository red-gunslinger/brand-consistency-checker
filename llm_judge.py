"""LLM-based tone and voice judgement (STUBBED).

The rule-based checks in ``rules.py`` catch mechanical violations: banned
words, terminology substitutions, and so on. They cannot tell whether a
document *sounds* like the brand — whether the tone is friendly, the voice
is confident without overpromising, the sentences are plain rather than
jargon-heavy. That subjective judgement is what this module is for.

It calls Claude, gives it the style guide's tone description plus the
document text, and asks it to assess how well the writing matches the
brand voice.

>>> NOT WIRED UP YET <<<
The function below is a stub. It defines the intended signature and return
shape, but it does NOT call the Claude API. API key handling and the real
request will be added in a follow-up step. Until then, ``judge_tone``
returns a clearly-marked placeholder so ``checker.py`` can run end to end.
"""

from __future__ import annotations

from dataclasses import dataclass, field


# We default to Claude Opus 4.8 (model id "claude-opus-4-8"), Anthropic's
# most capable Opus-tier model, when the real call is wired up.
DEFAULT_MODEL = "claude-opus-4-8"


@dataclass
class ToneJudgement:
    """The LLM's assessment of how well the document matches the brand voice.

    Attributes:
        score: A 1-10 rating of overall tone/voice alignment (None until
            the real call is implemented).
        summary: A one- or two-sentence overall verdict.
        issues: Specific tone/voice problems the model noticed, each as a
            short human-readable string.
        is_stub: True while this module is still a placeholder, so callers
            (and the report) can clearly flag that no real analysis ran.
    """

    score: int | None = None
    summary: str = ""
    issues: list[str] = field(default_factory=list)
    is_stub: bool = False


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
        voice.

    TODO: Wire up the real Claude API call. The intended shape is roughly:

        import anthropic

        # API key handling is deliberately left for a later step. The SDK
        # reads ANTHROPIC_API_KEY from the environment by default, so a
        # bare Anthropic() will usually "just work" once a key is set.
        client = anthropic.Anthropic()

        tone = style_guide.get("tone", "")
        brand = style_guide.get("brand_name", "the brand")

        system = (
            f"You are a brand editor for {brand}. Judge how well the "
            f"document matches this brand voice:\n\n{tone}"
        )

        # Use adaptive thinking so Claude decides how much to reason, and
        # structured outputs so we get back a predictable JSON object we
        # can map onto ToneJudgement (score/summary/issues).
        response = client.messages.create(
            model=model,
            max_tokens=1024,
            thinking={"type": "adaptive"},
            system=system,
            messages=[{"role": "user", "content": text}],
            output_config={
                "format": {
                    "type": "json_schema",
                    "schema": {
                        "type": "object",
                        "properties": {
                            "score": {"type": "integer"},
                            "summary": {"type": "string"},
                            "issues": {
                                "type": "array",
                                "items": {"type": "string"},
                            },
                        },
                        "required": ["score", "summary", "issues"],
                        "additionalProperties": False,
                    },
                }
            },
        )
        # ...then parse response and return a ToneJudgement(...).
    """
    # --- Placeholder behaviour (no API call yet) ---
    return ToneJudgement(
        score=None,
        summary=(
            "LLM tone check is not wired up yet. Once the Claude API call "
            "is implemented, this will contain a real assessment of how "
            "well the document matches the brand voice."
        ),
        issues=[],
        is_stub=True,
    )
