## Project 3 — Brand Consistency Checker

**Shipped:** Phase 2 (Claude Code Depth & Document Automation)
**Repo:** brand-consistency-checker · **PR:** #1 (4 commits, merged to main)

### The problem
Teams drift off-brand in two different ways, and the two need different tools.
Some drift is mechanical — a banned word, the wrong product spelling, a
deprecated term. That's deterministic: a rule either fires or it doesn't.
Other drift is tonal — copy that's technically clean but sounds nothing like
the brand's voice. That's a judgment call, and rules can't make it. This tool
does both, and keeps them separate on purpose.

### Approach
A CLI that checks `.docx` documents against brand guidelines using two
complementary layers:

1. **Rule-based checks** (`rules.py`) — deterministic, fast, free. Banned
   words, banned phrases, terminology substitutions. Runs with no API call.
2. **LLM tone judgment** (`llm_judge.py`) — the Claude API assesses whether the
   writing matches the brand's target voice, scored against `style_guide.json`
   with specific, quotable reasoning.

`checker.py` is the CLI entry point that runs both layers and merges the output.

### Why hybrid, and when to use each
The design principle here is the reusable lesson: **don't pay an LLM to do what
a regex can do, and don't ask a regex to make a judgment call.** Rule checks are
deterministic, auditable, and cost nothing — so they own everything with a
right answer. The LLM only handles what genuinely needs interpretation: tone.
Keeping the layers separate means a banned-word hit is never a matter of the
model's mood, and a tone score never depends on someone maintaining an
impossible list of "unprofessional phrases."

### Engineering
- **Multi-file project** with a clear separation of concerns (rules / judgment /
  CLI) rather than one monolithic script.
- **14 passing pytest tests** covering the deterministic layer — the part where
  correctness is checkable, so it's the part that's tested.
- **Custom Claude Code slash command** (`.claude/commands/check.md`, `/check`)
  so the check runs inside the dev loop, not just from the shell.
- **Git discipline:** feature branch, four meaningful commits (scaffold →
  gitignore/tracking cleanup → real API wiring → slash command), PR with a
  written summary, clean fast-forward merge.

### Verified
Ran end-to-end against a sample `.docx` seeded with intentional violations:
caught 17 rule-based issues and scored the tone 1/10 with specific, accurate
reasoning tied to the style guide. Both layers firing correctly on a real file.

### What I'd build next
- Config-driven rules (load banned terms from the same `style_guide.json`
  instead of code) so non-engineers can maintain the brand rules.
- Batch mode across a folder of docs, with a summary report.
- A confidence threshold on the tone score to flag borderline cases for human
  review rather than pass/fail.