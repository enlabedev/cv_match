# CV Match CLI 🚀

A powerful CLI tool to convert, match, and tailor CVs using AI, generating professional Harvard-style PDFs.

[![Tests](https://img.shields.io/badge/tests-33%20passed-brightgreen)]()
[![Coverage](https://img.shields.io/badge/coverage-87%25-green)]()
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)]()

## Features
-  **Ingestion**: Convert DOCX/PDF to Markdown (`ingest`).
-  **AI Match**: Analyze CV vs Job Description (`match`).
-  **AI Rewrite**: Tailor CV (Anti-hallucination) + diff (`rewrite`).
-  **Export**: Harvard-style PDF generation.

## Quick Start

```bash
# 1. Install
pip install -e .

# 2. Configure AI
cp .env.example .env
# Edit .env with your GEMINI_API_KEY or OPENROUTER_API_KEY

# 3. Run
python src/main.py ingest my_cv.docx
python src/main.py match my_cv.md job.txt --name my-app
python src/main.py rewrite my_cv.md job.txt --name my-app
```

## Commands

| Command | Description | Output |
|---------|-------------|--------|
| `ingest <file>` | Convert DOCX/PDF to MD | `<file>.md` |
| `generate <md>` | MD to PDF | `<file>_harvard.pdf` |
| `match <cv> <job> --name <slug>` | AI Analysis | `applications/<slug>/report.md` |
| `rewrite <cv> <job> --name <slug>` | AI Rewrite + PDF | `applications/<slug>/cv_tailored.pdf` |

## Development

```bash
# Run tests
python -m pytest

# Lint
ruff check .
```

## Project Structure
```
src/
├── main.py        # CLI (Typer)
├── services.py    # Business Logic
├── schemas.py     # Pydantic Models
├── ai.py          # AI Providers
├── converter.py   # DOCX/PDF Extraction
├── exporter.py    # PDF Generation
└── prompts.py     # AI Prompts
tests/             # 87% Coverage
templates/         # Harvard Style CSS/HTML
```

## Anti-Hallucination Policy
The `rewrite` command strictly prohibits:
- Inventing roles, companies, or skills.
- Adding information not present in the source CV.
