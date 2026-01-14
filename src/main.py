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
        md_content = convert_to_md(str(file_path))
        
        if not output_path:
            output_path = file_path.with_suffix(".md")
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(md_content)
        
        typer.echo(typer.style(f"Success! Saved to {output_path}", fg=typer.colors.GREEN))
        
        # Simple quality check warning
        if len(md_content) < 200:
             typer.echo(typer.style("WARNING: Extracted text is very short. Please check the output.", fg=typer.colors.YELLOW))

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
    Requires .env with API keys.
    """
    import json
    import os
    from src.ai import get_provider
    from src.prompts import MATCH_PROMPT_TEMPLATE

    # 1. Read Files
    with open(cv_path, "r", encoding="utf-8") as f:
        cv_text = f.read()
    with open(job_path, "r", encoding="utf-8") as f:
        job_text = f.read()

    # 2. Prepare Prompt and Context
    provider_name = os.getenv("AI_PROVIDER", "gemini")
    model_name = os.getenv("AI_MODEL", "default")
    
    typer.echo(typer.style("--- AI MATCH AUTHORIZATION ---", fg=typer.colors.CYAN, bold=True))
    typer.echo(f"Provider: {provider_name.upper()} (Model: {model_name})")
    typer.echo(f"CV: {cv_path.name} ({len(cv_text)} chars)")
    typer.echo(f"Job: {job_path.name} ({len(job_text)} chars)")
    typer.echo(typer.style("Standard API costs/privacy terms apply to your provider.", fg=typer.colors.YELLOW))
    
    # 3. Authorize
    if not typer.confirm("Do you authorize sending this data to the AI provider?"):
        typer.echo("Aborted by user.")
        raise typer.Exit()

    try:
        typer.echo("Analyzing... (this may take 10-20 seconds)")
        provider = get_provider()
        prompt = MATCH_PROMPT_TEMPLATE.format(cv_text=cv_text, job_text=job_text)
        
        # 4. Generate
        analysis = provider.generate(prompt)
        
        # 5. Save Output
        base_dir = Path("applications") / slug
        base_dir.mkdir(parents=True, exist_ok=True)
        
        # Save Report
        report_path = base_dir / "report.md"
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(analysis)
            
        # Save Meta
        meta_path = base_dir / "meta.json"
        meta = {
            "cv_file": str(cv_path),
            "job_file": str(job_path),
            "provider": provider_name,
            "model": model_name,
            "timestamp": "now" # In real app use datetime
        }
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)

        typer.echo(typer.style(f"Success! Report saved to {report_path}", fg=typer.colors.GREEN))
        
    except Exception as e:
        typer.echo(typer.style(f"AI Error: {e}", fg=typer.colors.RED))
        raise typer.Exit(code=1)

@app.command(name="rewrite")
def rewrite_cv(
    cv_path: Path = typer.Argument(..., exists=True, help="Path to Markdown CV"),
    job_path: Path = typer.Argument(..., exists=True, help="Path to Job Description"),
    slug: str = typer.Option(..., "--name", "-n", help="Slug for the application"),
):
    """
    Rewrite CV to match Job Description + Generate Diff + PDF.
    """
    import json
    import os
    from src.ai import get_provider
    from src.prompts import REWRITE_PROMPT_TEMPLATE

    # 1. Read Files
    with open(cv_path, "r", encoding="utf-8") as f:
        cv_text = f.read()
    with open(job_path, "r", encoding="utf-8") as f:
        job_text = f.read()

    # 2. Authorize
    provider_name = os.getenv("AI_PROVIDER", "gemini")
    typer.echo(typer.style("--- REWRITE & OPTIMIZE CV ---", fg=typer.colors.MAGENTA, bold=True))
    typer.echo(f"Sending to {provider_name.upper()}...")
    
    if not typer.confirm("Do you authorize AI processing (Anti-hallucination rules applied)?"):
        raise typer.Exit()

    try:
        typer.echo("Rewriting... (This can take 30-60s)")
        provider = get_provider()
        prompt = REWRITE_PROMPT_TEMPLATE.format(cv_text=cv_text, job_text=job_text)
        
        # 3. Generate
        full_response = provider.generate(prompt)
        
        # 4. Parse (Split by delimiter)
        parts = full_response.split("---SPLIT---")
        if len(parts) < 2:
            typer.echo(typer.style("Warning: AI output format malformed. Saving raw.", fg=typer.colors.YELLOW))
            new_cv = full_response
            diff_log = "# Change Log\nParsing failed."
        else:
            new_cv = parts[0].strip()
            diff_log = parts[1].strip()

        # 5. Save Outputs
        base_dir = Path("applications") / slug
        base_dir.mkdir(parents=True, exist_ok=True)
        
        # Save MD
        cv_out_md = base_dir / "cv_tailored.md"
        with open(cv_out_md, "w", encoding="utf-8") as f:
            f.write(new_cv)
            
        # Save Diff
        diff_out = base_dir / "diff.md"
        with open(diff_out, "w", encoding="utf-8") as f:
            f.write(diff_log)
            
        typer.echo(f"Saved tailored CV: {cv_out_md}")
        typer.echo(f"Saved change log: {diff_out}")
        
        # 6. Generate PDF
        cv_out_pdf = base_dir / "cv_tailored.pdf"
        generate_pdf_from_md(cv_out_md, cv_out_pdf)
        
        typer.echo(typer.style(f"Success! Optimized PDF: {cv_out_pdf}", fg=typer.colors.GREEN))

    except Exception as e:
        typer.echo(typer.style(f"Error: {e}", fg=typer.colors.RED))
        raise typer.Exit(code=1)

if __name__ == "__main__":
    app()
