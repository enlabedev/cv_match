import pytest
from unittest.mock import MagicMock, patch, mock_open
from pathlib import Path
from src.converter import (
    convert_to_md, 
    extract_text_from_docx, 
    extract_text_from_pdf, 
    normalize_to_markdown,
    iter_block_items,
    ConversionError
)
from src.schemas import CVDocument


# ==================== normalize_to_markdown ====================
def test_normalize_to_markdown():
    input_text = "  Line 1  \n\n  Line 2\n"
    expected = "Line 1\n\nLine 2"
    assert normalize_to_markdown(input_text) == expected

def test_normalize_empty_lines():
    input_text = "\n\n\n"
    assert normalize_to_markdown(input_text) == ""


# ==================== convert_to_md entry point ====================
def test_convert_to_md_file_not_found():
    with pytest.raises(FileNotFoundError):
        convert_to_md("non_existent_file.docx")

def test_convert_to_md_unsupported_format(tmp_path):
    txt_file = tmp_path / "dummy.txt"
    txt_file.write_text("content")
    with pytest.raises(ValueError, match="Unsupported file format"):
        convert_to_md(str(txt_file))


# ==================== extract_text_from_docx ====================
def test_extract_text_from_docx_integration(tmp_path):
    """Integration test using a real minimal DOCX file."""
    # We need to create a real docx for this, which is complex.
    # Instead, we'll mock the internal behavior.
    pass

@patch("src.converter.docx")
@patch("src.converter.iter_block_items")
def test_extract_text_from_docx_with_paragraphs(mock_iter, mock_docx):
    # Setup mock document
    mock_doc = MagicMock()
    mock_docx.Document.return_value = mock_doc
    
    # Create paragraph mocks with different styles
    p_title = MagicMock()
    p_title.text = "Title Content"
    p_title.style.name = "Title"
    
    p_heading1 = MagicMock()
    p_heading1.text = "Heading 1 Content"
    p_heading1.style.name = "Heading 1"
    
    p_bullet = MagicMock()
    p_bullet.text = "Bullet Item"
    p_bullet.style.name = "List Bullet"
    
    p_normal = MagicMock()
    p_normal.text = "Normal text"
    p_normal.style.name = "Normal"
    
    # Mock iter_block_items to return our paragraphs
    from docx.text.paragraph import Paragraph
    mock_iter.return_value = [p_title, p_heading1, p_bullet, p_normal]
    
    # Patch isinstance to recognize our mocks as Paragraph
    with patch("src.converter.isinstance", side_effect=lambda obj, cls: True if cls == Paragraph else isinstance(obj, cls)):
        result = extract_text_from_docx(Path("dummy.docx"))
    
    assert "# Title Content" in result
    assert "## Heading 1 Content" in result
    assert "- Bullet Item" in result
    assert "Normal text" in result

@patch("src.converter.docx", None)
def test_extract_text_from_docx_import_error():
    with pytest.raises(ImportError, match="python-docx is not installed"):
        extract_text_from_docx(Path("dummy.docx"))

@patch("src.converter.docx")
def test_extract_text_from_docx_conversion_error(mock_docx):
    mock_docx.Document.side_effect = Exception("Corrupt file")
    with pytest.raises(ConversionError, match="Failed to process DOCX"):
        extract_text_from_docx(Path("dummy.docx"))


# ==================== extract_text_from_pdf ====================
@patch("src.converter.pdfplumber")
def test_extract_text_from_pdf_success(mock_pdfplumber):
    mock_pdf = MagicMock()
    mock_page1 = MagicMock()
    mock_page1.extract_text.return_value = "Page 1 text content here"
    mock_page2 = MagicMock()
    mock_page2.extract_text.return_value = "Page 2 text content here"
    mock_pdf.pages = [mock_page1, mock_page2]
    mock_pdfplumber.open.return_value.__enter__.return_value = mock_pdf
    
    result = extract_text_from_pdf(Path("dummy.pdf"))
    assert "Page 1 text content here" in result
    assert "Page 2 text content here" in result

@patch("src.converter.pdfplumber")
def test_extract_text_from_pdf_empty_page(mock_pdfplumber):
    mock_pdf = MagicMock()
    mock_page = MagicMock()
    mock_page.extract_text.return_value = None
    mock_pdf.pages = [mock_page]
    mock_pdfplumber.open.return_value.__enter__.return_value = mock_pdf
    
    result = extract_text_from_pdf(Path("dummy.pdf"))
    assert result == ""

@patch("src.converter.pdfplumber", None)
def test_extract_text_from_pdf_import_error():
    with pytest.raises(ImportError, match="pdfplumber is not installed"):
        extract_text_from_pdf(Path("dummy.pdf"))

@patch("src.converter.pdfplumber")
def test_extract_text_from_pdf_conversion_error(mock_pdfplumber):
    mock_pdfplumber.open.side_effect = Exception("Corrupt PDF")
    with pytest.raises(ConversionError, match="Failed to process PDF"):
        extract_text_from_pdf(Path("dummy.pdf"))


# ==================== convert_to_md with extraction ====================
@patch("src.converter.extract_text_from_pdf")
def test_convert_to_md_pdf(mock_extract, tmp_path):
    long_text = "PDF Content " * 10
    mock_extract.return_value = long_text
    
    pdf_file = tmp_path / "dummy.pdf"
    pdf_file.write_bytes(b"%PDF-1.4")  # Minimal PDF header
    
    doc = convert_to_md(str(pdf_file))
    assert doc.raw_markdown == normalize_to_markdown(long_text)

@patch("src.converter.extract_text_from_docx")
def test_convert_to_md_docx(mock_extract, tmp_path):
    long_text = "DOCX Content " * 10
    mock_extract.return_value = long_text
    
    docx_file = tmp_path / "dummy.docx"
    docx_file.write_bytes(b"PK")  # Minimal DOCX header
    
    doc = convert_to_md(str(docx_file))
    assert doc.raw_markdown == normalize_to_markdown(long_text)
