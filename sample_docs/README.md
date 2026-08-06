# sample_docs

Put a sample `.docx` file here to try the checker against, for example:

```
python checker.py sample_docs/example.docx
```

This folder is intentionally kept in the repo so the path exists; add your
own `.docx` files as needed. (You mentioned you'll drop one in here
manually.)

A quick way to create a test document from Python:

```python
from docx import Document

doc = Document()
doc.add_paragraph("Our world-class, best in class platform lets each user "
                  "utilize seamless workflows. Click here to log in.")
doc.save("sample_docs/example.docx")
```

Running the checker on that document should surface several rule-based
findings (banned words, a banned phrase, and terminology substitutions).
