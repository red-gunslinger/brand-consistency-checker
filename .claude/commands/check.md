---
description: Run the Brand Consistency Checker on a .docx file and summarize the report
argument-hint: [path/to/document.docx]
allowed-tools: Bash(.venv/Scripts/python.exe:*)
---

<!--
  /check  —  Brand Consistency Checker slash command
  ==========================================================================
  WHAT THIS DOES
    Runs the project's checker (checker.py) against a Word (.docx) document
    and reports the results: the deterministic rule-based findings (banned
    words/phrases and terminology) plus the LLM tone/voice judgement.

  HOW TO USE
    /check path/to/document.docx   ->  checks that specific file
    /check                         ->  checks the bundled sample document
                                       (sample_docs/example.docx)

  NOTES FOR FUTURE CONTRIBUTORS
    * The checker MUST run inside the project's virtual environment. It
      depends on python-docx and anthropic, which are installed in .venv —
      NOT in the global Python. On this Windows setup the venv interpreter
      is `.venv/Scripts/python.exe`. (On macOS/Linux it would instead be
      `.venv/bin/python`; update the command below if you port this.)
    * `$ARGUMENTS` below is replaced by whatever the user typed after
      "/check". When it is empty we fall back to the bundled sample document
      so the command always does something useful.
    * Invoke the interpreter exactly as `.venv/Scripts/python.exe` (no `./`
      prefix) so it matches the `allowed-tools` permission above and doesn't
      trigger an extra approval prompt.
    * If checker.py's CLI ever changes, keep this file and README.md in sync.
  -->

Run the Brand Consistency Checker on a `.docx` document.

The file path the user provided (may be empty): `$ARGUMENTS`

Do the following:

1. Determine the target file. If the path above is empty, use the default
   `sample_docs/example.docx`.

2. Run the checker with the project's virtual-environment interpreter — do
   NOT use the global `python`:

   ```
   .venv/Scripts/python.exe checker.py <path>
   ```

3. Show the checker's output, then give a brief summary: the number of
   rule-based findings (grouped by kind — banned words, banned phrases,
   terminology) and the LLM tone/voice verdict if one is present.
