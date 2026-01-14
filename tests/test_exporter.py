import pytest
from unittest.mock import MagicMock, patch, mock_open
from src.exporter import Exporter, generate_pdf_from_md
from pathlib import Path

@pytest.fixture
def mock_template_env():
    with patch("src.exporter.Environment") as mock_env:
        mock_template = MagicMock()
        mock_env.return_value.get_template.return_value = mock_template
        yield mock_env

@patch("src.exporter.pisa.CreatePDF")
def test_convert_md_to_pdf_success(mock_pisa, mock_template_env):
    # Setup
    exporter = Exporter(template_dir="templates")
    mock_template = mock_template_env.return_value.get_template.return_value
    mock_template.render.return_value = "<html>Content</html>"
    
    mock_pisa.return_value.err = 0 # Success
    
    # Act
    with patch("builtins.open", mock_open()):
        result = exporter.convert_md_to_pdf("# Title", "output.pdf")
    
    # Assert
    assert result == "output.pdf"
    mock_template.render.assert_called_once()
    mock_pisa.assert_called_once()

@patch("src.exporter.pisa.CreatePDF")
def test_convert_md_to_pdf_error(mock_pisa, mock_template_env):
    # Setup
    exporter = Exporter()
    mock_pisa.return_value.err = 1 # Error
    
    # Act & Assert
    with patch("builtins.open", mock_open()):
        with pytest.raises(RuntimeError, match="PDF generation error"):
            exporter.convert_md_to_pdf("# Title", "output.pdf")

@patch("src.exporter.Exporter")
def test_generate_pdf_from_md_wrapper(mock_class):
    # Helper wrapper test
    with patch("pathlib.Path.exists", return_value=True), \
         patch("builtins.open", mock_open(read_data="# MD Content")):
         
         generate_pdf_from_md(Path("input.md"), Path("output.pdf"))
         
         mock_class.return_value.convert_md_to_pdf.assert_called_with("# MD Content", str(Path("output.pdf")))
