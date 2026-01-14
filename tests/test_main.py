import pytest
from typer.testing import CliRunner
from src.main import app
from unittest.mock import patch, MagicMock
from pathlib import Path

runner = CliRunner()


# ==================== ingest command ====================
@patch("src.main.convert_to_md")
def test_ingest_command_success(mock_convert):
    mock_doc = MagicMock()
    mock_doc.raw_markdown = "# Valid CV Content"
    mock_convert.return_value = mock_doc
    
    with runner.isolated_filesystem():
        with open("cv.docx", "wb") as f:
            f.write(b"dummy docx content")
            
        result = runner.invoke(app, ["ingest", "cv.docx"])
        
        assert result.exit_code == 0
        assert "Success" in result.stdout
        with open("cv.md", "r") as f:
            assert f.read() == "# Valid CV Content"

@patch("src.main.convert_to_md")
def test_ingest_command_error(mock_convert):
    mock_convert.side_effect = ValueError("Unsupported format")
    
    with runner.isolated_filesystem():
        with open("cv.txt", "w") as f:
            f.write("dummy")
            
        result = runner.invoke(app, ["ingest", "cv.txt"])
        
        assert result.exit_code == 1
        assert "Error" in result.stdout


# ==================== generate command ====================
@patch("src.main.generate_pdf_from_md")
def test_generate_command_success(mock_gen):
    with runner.isolated_filesystem():
        with open("cv.md", "w", encoding="utf-8") as f:
            f.write("# My CV")
            
        result = runner.invoke(app, ["generate", "cv.md"])
        
        assert result.exit_code == 0
        assert "Success" in result.stdout
        mock_gen.assert_called_once()

@patch("src.main.generate_pdf_from_md")
def test_generate_command_with_output(mock_gen):
    with runner.isolated_filesystem():
        with open("cv.md", "w", encoding="utf-8") as f:
            f.write("# My CV")
            
        result = runner.invoke(app, ["generate", "cv.md", "--output", "custom.pdf"])
        
        assert result.exit_code == 0
        # Check that the custom path was used
        call_args = mock_gen.call_args
        assert "custom.pdf" in str(call_args)

@patch("src.main.generate_pdf_from_md")
def test_generate_command_error(mock_gen):
    mock_gen.side_effect = RuntimeError("PDF generation failed")
    
    with runner.isolated_filesystem():
        with open("cv.md", "w", encoding="utf-8") as f:
            f.write("# My CV")
            
        result = runner.invoke(app, ["generate", "cv.md"])
        
        assert result.exit_code == 1
        assert "Error" in result.stdout


# ==================== match command ====================
@patch("src.services.CVService")
@patch("src.ai.get_provider")
def test_match_command_success(mock_get_provider, mock_cv_service):
    mock_service_instance = MagicMock()
    mock_cv_service.return_value = mock_service_instance
    mock_service_instance.process_match.return_value = "# Report Content"
    
    with runner.isolated_filesystem():
        with open("cv.md", "w", encoding="utf-8") as f: 
            f.write("CV Content " * 10)
        with open("job.txt", "w", encoding="utf-8") as f: 
            f.write("Job Content " * 5)
        
        result = runner.invoke(app, ["match", "cv.md", "job.txt", "--name", "test"], input="y\n")
        
        assert result.exit_code == 0, result.output
        assert "Success" in result.stdout

@patch("src.services.CVService")
@patch("src.ai.get_provider")
def test_match_command_declined(mock_get_provider, mock_cv_service):
    with runner.isolated_filesystem():
        with open("cv.md", "w", encoding="utf-8") as f: 
            f.write("CV Content " * 10)
        with open("job.txt", "w", encoding="utf-8") as f: 
            f.write("Job Content " * 5)
        
        result = runner.invoke(app, ["match", "cv.md", "job.txt", "--name", "test"], input="n\n")
        
        # Typer.Exit() with no code = 0 (user declined gracefully)
        assert result.exit_code == 0

def test_match_command_validation_error():
    with runner.isolated_filesystem():
        with open("cv.md", "w", encoding="utf-8") as f: 
            f.write("Short")  # Too short
        with open("job.txt", "w", encoding="utf-8") as f: 
            f.write("Job")
        
        result = runner.invoke(app, ["match", "cv.md", "job.txt", "--name", "test"], input="y\n")
        
        assert result.exit_code == 1
        assert "Input Error" in result.stdout


# ==================== rewrite command ====================
@patch("src.services.CVService")
@patch("src.ai.get_provider")
@patch("src.exporter.Exporter")
def test_rewrite_command_success(mock_exporter, mock_get_provider, mock_cv_service):
    mock_service_instance = MagicMock()
    mock_cv_service.return_value = mock_service_instance
    
    from src.schemas import RewriteOutput
    mock_service_instance.process_rewrite.return_value = RewriteOutput(
        tailored_markdown="# Rewritten CV",
        diff_log="# Changes Made"
    )
    
    with runner.isolated_filesystem():
        with open("cv.md", "w", encoding="utf-8") as f: 
            f.write("CV Content " * 10)
        with open("job.txt", "w", encoding="utf-8") as f: 
            f.write("Job Content " * 5)
        
        result = runner.invoke(app, ["rewrite", "cv.md", "job.txt", "--name", "test"], input="y\n")
        
        assert result.exit_code == 0, result.output
        assert "Success" in result.stdout

@patch("src.services.CVService")
@patch("src.ai.get_provider")
@patch("src.exporter.Exporter")
def test_rewrite_command_declined(mock_exporter, mock_get_provider, mock_cv_service):
    with runner.isolated_filesystem():
        with open("cv.md", "w", encoding="utf-8") as f: 
            f.write("CV Content " * 10)
        with open("job.txt", "w", encoding="utf-8") as f: 
            f.write("Job Content " * 5)
        
        result = runner.invoke(app, ["rewrite", "cv.md", "job.txt", "--name", "test"], input="n\n")
        
        assert result.exit_code == 0  # User declined gracefully
