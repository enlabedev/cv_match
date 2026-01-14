import logging
from pathlib import Path
from typing import Optional

try:
    import docx
except ImportError:
    docx = None

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

logger = logging.getLogger(__name__)

class ConversionError(Exception):
    pass

from docx.document import Document
from docx.text.paragraph import Paragraph
from docx.table import Table

def iter_block_items(parent):
    if isinstance(parent, Document):
        parent_elm = parent.element.body
    else:
        raise ValueError("Unsupported parent type")

    for child in parent_elm.iterchildren():
        if child.tag.endswith('p'):
            yield Paragraph(child, parent)
        elif child.tag.endswith('tbl'):
            yield Table(child, parent)

def extract_text_from_docx(file_path: Path) -> str:
    if not docx:
        raise ImportError("python-docx is not installed.")
    
    try:
        doc = docx.Document(file_path)
        full_text = []
        
        for block in iter_block_items(doc):
            if isinstance(block, Paragraph):
                text = block.text.strip()
                if not text:
                    continue
                
                # Style Detection
                style_name = block.style.name.lower()
                prefix = ""
                if 'title' in style_name:
                    prefix = "# "
                elif 'heading 1' in style_name:
                    prefix = "## "
                elif 'heading 2' in style_name:
                    prefix = "### "
                elif 'heading 3' in style_name:
                    prefix = "#### "
                elif 'list bullet' in style_name:
                    prefix = "- "
                elif 'list number' in style_name:
                    prefix = "1. "
                
                full_text.append(f"{prefix}{text}")
            
            elif isinstance(block, Table):
                # Basic Markdown Table
                rows_md = []
                for i, row in enumerate(block.rows):
                    cells = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
                    row_str = "| " + " | ".join(cells) + " |"
                    rows_md.append(row_str)
                    
                    # Add separator after header (first row assumed header)
                    if i == 0:
                        sep = "| " + " | ".join(["---"] * len(cells)) + " |"
                        rows_md.append(sep)
                
                full_text.append("\n".join(rows_md))

        return "\n\n".join(full_text)
    except Exception as e:
        raise ConversionError(f"Failed to process DOCX: {e}")

def extract_text_from_pdf(file_path: Path) -> str:
    if not pdfplumber:
        raise ImportError("pdfplumber is not installed.")

    try:
        full_text = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    full_text.append(text)
        return "\n\n".join(full_text)
    except Exception as e:
        raise ConversionError(f"Failed to process PDF: {e}")

def normalize_to_markdown(text: str) -> str:
    """
    Basic normalization.
    - Ensures unified newlines.
    - Could attempt to detect headers based on capitalization or length, but
      for MVP-0 we just sanitize.
    """
    clean_lines = []
    for line in text.split('\n'):
        stripped = line.strip()
        if stripped:
            clean_lines.append(stripped)
    
    # Just join with double newlines to treat as paragraphs
    return "\n\n".join(clean_lines)

from src.schemas import CVDocument

def convert_to_md(file_path: str) -> CVDocument:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    ext = path.suffix.lower()
    raw_text = ""

    if ext == ".docx":
        raw_text = extract_text_from_docx(path)
    elif ext == ".pdf":
        raw_text = extract_text_from_pdf(path)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
    
    # Validation happens automatically within the model
    return CVDocument(raw_markdown=normalize_to_markdown(raw_text), source_path=str(path))
