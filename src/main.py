import typer
import logging
import sys
import os
from pathlib import Path
from typing import Optional

# Ensure project root is in path so 'src' module can be imported
sys.path.append(str(Path(__file__).parent.parent))

from src.converter import convert_to_md
from src.exporter import generate_pdf_from_md

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger("cvmatch")

app = typer.Typer(help="CV Match CLI - Convert and Format CVs")

@app.command()
def ingest(
    file_path: Path = typer.Argument(..., exists=True, help="Path to DOCX or PDF CV"),
    output_path: Optional[Path] = typer.Option(None, "--output", "-o", help="Path to save Markdown file")
):
    """
    Ingest a CV (DOCX/PDF) and convert it to Markdown.
    """
    try:
        typer.echo(f"Ingesting {file_path}...")
        cv_doc = convert_to_md(str(file_path))
        
        if not output_path:
            output_path = file_path.with_suffix(".md")
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(cv_doc.raw_markdown)
        
        typer.echo(typer.style(f"Success! Saved to {output_path}", fg=typer.colors.GREEN))

    except Exception as e:
        typer.echo(typer.style(f"Error: {e}", fg=typer.colors.RED))
        raise typer.Exit(code=1)

@app.command()
def generate(
    md_file: Path = typer.Argument(..., exists=True, help="Path to Markdown CV"),
    output_file: Optional[Path] = typer.Option(None, "--output", "-o", help="Path to save PDF"),
):
    """
    Generate a Harvard-style PDF from a Markdown CV.
    """
    try:
        if not output_file:
            # Default to appending _harvard.pdf
            output_file = md_file.parent / (md_file.stem + "_harvard.pdf")

        typer.echo(f"Generating PDF for {md_file}...")
        generate_pdf_from_md(md_file, output_file)
        
        typer.echo(typer.style(f"Success! PDF created at {output_file}", fg=typer.colors.GREEN))

    except Exception as e:
        typer.echo(typer.style(f"Error: {e}", fg=typer.colors.RED))
        raise typer.Exit(code=1)

@app.command(name="match")
def match_cv(
    cv_path: Path = typer.Argument(..., exists=True, help="Path to Markdown CV"),
    job_path: Path = typer.Argument(..., exists=True, help="Path to Job Description (TXT/MD)"),
    slug: str = typer.Option(..., "--name", "-n", help="Slug for the application (e.g. 'senior-dev-google')"),
):
    """
    Analyze CV against a Job Description using AI.
    """
    import json
    import os
    from src.ai import get_provider
    from src.schemas import CVDocument, JobDescription
    from src.services import CVService

    # 1. Read & Validate Inputs (Adapters)
    try:
        with open(cv_path, "r", encoding="utf-8") as f:
            cv_text = f.read()
        cv_doc = CVDocument(raw_markdown=cv_text, source_path=str(cv_path)) # Validates length

        with open(job_path, "r", encoding="utf-8") as f:
            job_text = f.read()
        job_doc = JobDescription(text=job_text, source_path=str(job_path))

    except ValueError as e:
        typer.echo(typer.style(f"Input Error: {e}", fg=typer.colors.RED))
        raise typer.Exit(code=1)

    # 2. Authorize
    provider_name = os.getenv("AI_PROVIDER", "gemini")
    typer.echo(typer.style("--- AI MATCH ---", fg=typer.colors.CYAN))
    if not typer.confirm(f"Authorize {provider_name.upper()}?"):
        raise typer.Exit()

    # 3. Instantiate Service & Execute
    try:
        typer.echo("Analyzing...")
        provider = get_provider()
        service = CVService(ai_provider=provider)
        
        report_md = service.process_match(cv_doc, job_doc)
        
        # 4. Save Output
        base_dir = Path("applications") / slug
        base_dir.mkdir(parents=True, exist_ok=True)
        
        with open(base_dir / "report.md", "w", encoding="utf-8") as f:
            f.write(report_md)
            
        typer.echo(typer.style(f"Success! {base_dir / 'report.md'}", fg=typer.colors.GREEN))

    except Exception as e:
        typer.echo(typer.style(f"Service Error: {e}", fg=typer.colors.RED))
        raise typer.Exit(code=1)

@app.command(name="rewrite")
def rewrite_cv(
    cv_path: Path = typer.Argument(..., exists=True, help="Path to Markdown CV"),
    job_path: Path = typer.Argument(..., exists=True, help="Path to Job Description"),
    slug: str = typer.Option(..., "--name", "-n", help="Slug for the application"),
):
    """
    Rewrite CV + Generate Diff + PDF.
    """
    import os
    from src.ai import get_provider
    from src.schemas import CVDocument, JobDescription
    from src.services import CVService
    from src.exporter import Exporter

    # 1. Inputs
    with open(cv_path, "r", encoding="utf-8") as f:
        cv_text = f.read()
    with open(job_path, "r", encoding="utf-8") as f:
        job_text = f.read()
            
    cv_doc = CVDocument(raw_markdown=cv_text, source_path=str(cv_path))
    job_doc = JobDescription(text=job_text, source_path=str(job_path))

    # 2. Authorize
    if not typer.confirm(f"Authorize AI Rewrite (Strict Mode)?"):
        raise typer.Exit()

    # 3. Service Execution
    try:
        typer.echo("Rewriting options...")
        base_dir = Path(__file__).parent.parent
        
        provider = get_provider()
        exporter = Exporter(template_dir=str(base_dir / "templates"))
        service = CVService(ai_provider=provider, exporter=exporter)
        
        result = service.process_rewrite(cv_doc, job_doc)
        
        # 4. Save
        out_dir = Path("applications") / slug
        out_dir.mkdir(parents=True, exist_ok=True)
        
        cv_out = out_dir / "cv_tailored.md"
        with open(cv_out, "w", encoding="utf-8") as f:
            f.write(result.tailored_markdown)
            
        diff_out = out_dir / "diff.md"
        with open(diff_out, "w", encoding="utf-8") as f:
            f.write(result.diff_log)
            
        # 5. Export PDF via Service
        pdf_out = out_dir / "cv_tailored.pdf"
        service.export_pdf(result.tailored_markdown, str(pdf_out))
        
        typer.echo(typer.style(f"Success! {pdf_out}", fg=typer.colors.GREEN))
        
    except Exception as e:
        typer.echo(typer.style(f"Error: {e}", fg=typer.colors.RED))
        raise typer.Exit(code=1)

if __name__ == "__main__":
    app()
