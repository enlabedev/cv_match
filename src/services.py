import logging
from typing import Optional
from pathlib import Path
from src.schemas import CVDocument, JobDescription, RewriteOutput
from src.ai import AIProvider
from src.exporter import Exporter
from src.prompts import MATCH_PROMPT_TEMPLATE, REWRITE_PROMPT_TEMPLATE

logger = logging.getLogger(__name__)

class CVService:
    def __init__(self, ai_provider: AIProvider, exporter: Optional[Exporter] = None):
        self.ai = ai_provider
        self.exporter = exporter

    def process_match(self, cv: CVDocument, job: JobDescription) -> str:
        """
        Orchestrates the matching process.
        Returns the raw markdown report.
        """
        logger.info(f"Matching CV (src={cv.source_path}) against Job...")
        
        prompt = MATCH_PROMPT_TEMPLATE.format(
            cv_text=cv.raw_markdown, 
            job_text=job.text
        )
        
        return self.ai.generate(prompt)

    def process_rewrite(self, cv: CVDocument, job: JobDescription) -> RewriteOutput:
        """
        Orchestrates the rewrite process.
        Returns extracted tailored markdown and diff log.
        """
        logger.info(f"Rewriting CV (src={cv.source_path})...")
        
        prompt = REWRITE_PROMPT_TEMPLATE.format(
            cv_text=cv.raw_markdown,
            job_text=job.text
        )
        
        full_response = self.ai.generate(prompt)
        
        # Parse Logic (moved from main.py)
        parts = full_response.split("---SPLIT---")
        if len(parts) < 2:
            logger.warning("AI output format malformed. Returning raw response.")
            return RewriteOutput(
                tailored_markdown=full_response,
                diff_log="# Change Log\nParsing failed. Check raw output."
            )
            
        return RewriteOutput(
            tailored_markdown=parts[0].strip(),
            diff_log=parts[1].strip()
        )

    def export_pdf(self, md_content: str, output_path: str):
        """Delegates to Exporter if available."""
        if not self.exporter:
            raise RuntimeError("Exporter not initialized in Service")
        self.exporter.convert_md_to_pdf(md_content, output_path)
