# Brand Consistency Checker

A small, learning-focused tool that checks a Word (`.docx`) document against
a brand style guide. It combines two complementary approaches and keeps
their results clearly separated in the report:

1. **Rule-based checks** (deterministic, fast, free) — banned words, banned
   phrases, and required terminology substitutions. See `rules.py`.
2. **LLM judgement** (subjective) — how well the document's *tone and voice*
   match the brand, using the Claude API. See `llm_judge.py`.

   > ⚠️ The LLM check is **stubbed out for now**. `llm_judge.py` defines the
   > function signature and return shape but does not call Claude yet — API
   > key handling and the real request will be wired up in a later step.

## Project structure

```
brand-consistency-checker/
├── README.md            # this file
├── requirements.txt     # python-docx, anthropic
├── style_guide.json     # example brand rules: banned words/phrases, terminology, tone
├── rules.py             # deterministic rule-based checks
├── llm_judge.py         # Claude-based tone/voice judge (currently a stub)
├── checker.py           # main script: reads a .docx, runs both checks, prints a report
├── tests/
│   └── test_rules.py    # pytest tests for the rule-based checks
└── sample_docs/         # drop a sample .docx here to try it out
```

## Setup

You'll need Python 3.10 or newer (the code uses `X | Y` type hints).

```bash
# From the project root:
python -m venv .venv

# Activate the virtual environment:
#   Windows (PowerShell):  .venv\Scripts\Activate.ps1
#   macOS / Linux:         source .venv/bin/activate

pip install -r requirements.txt
```

## Usage

```bash
# Check a document against the default style_guide.json:
python checker.py sample_docs/example.docx

# Or point at a different style guide:
python checker.py sample_docs/example.docx --style-guide my_guide.json
```

The report is printed in two sections — rule-based findings first, then the
LLM tone/voice judgement (currently a clearly-labelled placeholder).

The script exits with status `1` if any rule-based issues were found and `0`
if the document is clean, which is convenient for scripting or CI.

Don't have a `.docx` handy? `sample_docs/README.md` has a two-line snippet to
generate one.

## The style guide

`style_guide.json` is where the brand rules live. It has four parts:

- `brand_name` — used for context.
- `tone` — a prose description of the target voice (used by the LLM judge).
- `banned_words` — single words that should never appear.
- `banned_phrases` — multi-word phrases that should never appear.
- `terminology` — `{ "avoid": ..., "prefer": ..., "reason": ... }` rules that
  suggest a preferred replacement for a discouraged term.

Edit this file to match your own brand — the checks read directly from it.

## Running the tests

```bash
pip install pytest
pytest
```

The tests in `tests/test_rules.py` cover the deterministic checks in
`rules.py` (case-insensitivity, whole-word matching, phrase matching across
whitespace, terminology suggestions, and the combined entry point).

## Next steps

- Wire up the real Claude API call in `llm_judge.py` (including API key
  handling) so the tone/voice judgement runs for real.
- Report line/paragraph numbers alongside each rule-based finding.
- Optionally extend `read_docx` in `checker.py` to cover tables and headers.
