from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from pathlib import Path

class CVDocument(BaseModel):
    """Represents a processed CV with its raw content and source."""
    raw_markdown: str = Field(..., description="The full markdown content extracted from the file.")
    source_path: str = Field(..., description="Absolute path to the source file.")
    
    @field_validator('raw_markdown')
    @classmethod
    def check_length(cls, v: str) -> str:
        if len(v.strip()) < 50:
            raise ValueError(f"Extracted content is too short ({len(v.strip())} chars). Possible OCR failure or empty file.")
        return v

class JobDescription(BaseModel):
    """Represents the target job description."""
    text: str = Field(..., min_length=10, description="The full text of the job description.")
    source_path: Optional[str] = None

class AIConfig(BaseModel):
    """Configuration for AI generation."""
    provider: str
    model: str
    temperature: float = 0.7

class RewriteOutput(BaseModel):
    """Structured output from a rewrite operation."""
    tailored_markdown: str
    diff_log: str
