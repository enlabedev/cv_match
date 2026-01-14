import pytest
from pydantic import ValidationError
from src.schemas import CVDocument

def test_cv_document_valid():
    content = "This is a valid CV content that is definitely longer than 50 characters."
    doc = CVDocument(raw_markdown=content, source_path="dummy.md")
    assert doc.raw_markdown == content
    assert doc.source_path == "dummy.md"

def test_cv_document_too_short():
    with pytest.raises(ValidationError) as excinfo:
        CVDocument(raw_markdown="Too short", source_path="dummy.md")
    
    assert "too short" in str(excinfo.value)

def test_cv_document_empty():
    with pytest.raises(ValidationError):
        CVDocument(raw_markdown="", source_path="dummy.md")
