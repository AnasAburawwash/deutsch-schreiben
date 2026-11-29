"""deutsch-schreiben: trace-over practice sheets for German exam writing tasks.

Planned layout (modules are added with the deliverables that need them):

- ``schema``     pydantic model of a task file (docs/task-schema.md)
- ``intake``     detect → extract_text | render → preprocess → split → structure → validate
- ``ocr``        the ``OcrEngine`` interface and one adapter per candidate
- ``benchmark``  test-set discovery, metrics, scoring and reports (ADR 0006)
- ``cli``        the ``ds`` command that DVC stages call
"""

from importlib.metadata import version

__version__ = version("deutsch-schreiben")
