"""Brand Consistency Checker — main entry point.

Reads a .docx file, runs two kinds of check against it, and prints a
report that keeps the two clearly separated:

  1. Rule-based findings (deterministic, from ``rules.py``): banned words,
     banned phrases, and terminology substitutions.
  2. LLM judgement (subjective, from ``llm_judge.py``): tone and voice.
     This part is currently stubbed and will say so in the report.

Usage:
    python checker.py path/to/document.docx
    python checker.py path/to/document.docx --style-guide my_guide.json
"""

from __future__ import annotations

import argparse
import os
import sys

from docx import Document  # provided by the python-docx package

import rules
from llm_judge import judge_tone


def read_docx(path: str) -> str:
    """Read a .docx file and return its text as a single string.

    We join paragraphs with newlines. python-docx exposes each paragraph's
    plain text via ``paragraph.text``; this ignores tables, headers, and
    footers, which is fine for a first version.
    """
    document = Document(path)
    return "\n".join(paragraph.text for paragraph in document.paragraphs)


def print_rule_findings(findings: list[rules.Finding]) -> None:
    """Print the deterministic, rule-based section of the report."""
    print("=" * 70)
    print("RULE-BASED FINDINGS (deterministic checks)")
    print("=" * 70)

    if not findings:
        print("No banned words, banned phrases, or terminology issues found.\n")
        return

    print(f"{len(findings)} issue(s) found:\n")
    for i, finding in enumerate(findings, start=1):
        print(f"{i}. [{finding.kind}] {finding.message}")
        print(f'   matched: "{finding.matched_text}"')
        if finding.suggestion:
            print(f'   suggestion: use "{finding.suggestion}"')
        if finding.context:
            print(f"   context: {finding.context}")
        print()


def print_llm_judgement(judgement) -> None:
    """Print the subjective, LLM-based tone/voice section of the report."""
    print("=" * 70)
    print("LLM JUDGEMENT (tone & voice)")
    print("=" * 70)

    if judgement.is_stub:
        print("[stub] The Claude API call is not implemented yet.")
        print(f"       {judgement.summary}\n")
        return

    if judgement.score is not None:
        print(f"Tone/voice score: {judgement.score}/10")
    print(f"Summary: {judgement.summary}\n")

    if judgement.issues:
        print("Tone/voice issues:")
        for i, issue in enumerate(judgement.issues, start=1):
            print(f"  {i}. {issue}")
    else:
        print("No specific tone/voice issues noted.")
    print()


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, run both checks, and print the report.

    Returns a process exit code: 0 if no rule-based issues were found,
    1 if there were (handy for scripting or CI), and 2 for input errors.
    """
    parser = argparse.ArgumentParser(
        description="Check a .docx file for brand consistency."
    )
    parser.add_argument("docx_path", help="Path to the .docx file to check.")
    parser.add_argument(
        "--style-guide",
        default="style_guide.json",
        help="Path to the style guide JSON (default: style_guide.json).",
    )
    args = parser.parse_args(argv)

    # --- Validate inputs early with friendly messages. ---
    if not os.path.isfile(args.docx_path):
        print(f"Error: file not found: {args.docx_path}", file=sys.stderr)
        return 2
    if not args.docx_path.lower().endswith(".docx"):
        print("Error: input must be a .docx file.", file=sys.stderr)
        return 2
    if not os.path.isfile(args.style_guide):
        print(
            f"Error: style guide not found: {args.style_guide}",
            file=sys.stderr,
        )
        return 2

    # --- Load inputs. ---
    style_guide = rules.load_style_guide(args.style_guide)
    text = read_docx(args.docx_path)

    print(f'\nChecking "{args.docx_path}" against "{args.style_guide}"\n')

    # --- Run both kinds of check. ---
    rule_findings = rules.run_rule_checks(text, style_guide)
    tone_judgement = judge_tone(text, style_guide)

    # --- Report, keeping the two kinds of finding separate. ---
    print_rule_findings(rule_findings)
    print_llm_judgement(tone_judgement)

    return 1 if rule_findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
