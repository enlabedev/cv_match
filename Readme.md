# CV Match CLI 🚀

A powerful CLI tool to convert, match, and tailor CVs using AI, generating professional Harvard-style PDFs.

## Features
1.  **Ingestion**: Convert raw DOCX/PDF to Markdown (`ingest`).
2.  **AI Match**: Analyze CV vs Job Description to get a score and gap analysis (`match`).
3.  **AI Rewrite**: Tailor the CV to a specific job (No hallucinations allowed) and generate a diff (`rewrite`).
4.  **Export**: Auto-generate Harvard-style PDFs.

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Configure AI Provider**:
    ```bash
    cp .env.example .env
    ```    
    Edit .env with your API keys.   

## Usage

### 1. Ingest (Convert to MD)
```bash
python src/main.py ingest my_cv.docx
# Output: my_cv.md
```

### 2. Match (Analyze Fit)
Get a score, critical gaps, and recommendations.
```bash
python src/main.py match my_cv.md job.txt --name google-senior-dev
# Output: applications/google-senior-dev/report.md
```

### 3. Rewrite (Tailor & Export)
Rewrite the CV to highlight relevant skills (without inventing facts) and generate a PDF.
```bash
python src/main.py rewrite my_cv.md job.txt --name google-senior-dev
# Output: 
#   applications/google-senior-dev/cv_tailored.md
#   applications/google-senior-dev/diff.md
#   applications/google-senior-dev/cv_tailored.pdf
```

### 4. Generate PDF (Manual)
If you edited the markdown manually and want to re-export:
```bash
python src/main.py generate my_cv.md
```

## Anti-Hallucination Policy
The `rewrite` command uses strict prompting rules:
- **No Invention**: Never adds roles/companies/degrees not in source.
- **Rephrasing Only**: Optimizes existing content for keywords.

## Project Structure
- `src/main.py`: CLI Entrypoint.
- `src/ai.py`: AI Provider logic (Gemini/OpenRouter).
- `src/prompts.py`: strict prompts for Match and Rewrite.
- `templates/`: HTML/CSS for Harvard style.
