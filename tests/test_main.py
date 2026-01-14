from typer.testing import CliRunner
from src.main import app
from unittest.mock import patch, MagicMock

runner = CliRunner()

@patch("src.main.convert_to_md")
def test_ingest_command(mock_convert):
    # Setup
    mock_doc = MagicMock()
    mock_doc.raw_markdown = "# Content"
    mock_convert.return_value = mock_doc
    
    with runner.isolated_filesystem():
        with open("cv.docx", "w") as f:
            f.write("dummy")
            
        result = runner.invoke(app, ["ingest", "cv.docx"])
        
        assert result.exit_code == 0
        assert "Success" in result.stdout
        with open("cv.md", "r") as f:
            assert f.read() == "# Content"

@patch("src.services.CVService")
@patch("src.ai.get_provider")
def test_match_command(mock_get_provider, mock_cv_service):
    # Setup
    mock_service_instance = MagicMock()
    mock_cv_service.return_value = mock_service_instance
    mock_service_instance.process_match.return_value = "# Report"
    
    with runner.isolated_filesystem():
        with open("cv.md", "w", encoding="utf-8") as f: f.write("CV Content " * 10)
        with open("job.txt", "w", encoding="utf-8") as f: f.write("Job Content " * 5)
        
        # We need to answer the confirmation prompt with 'y'
        result = runner.invoke(app, ["match", "cv.md", "job.txt", "--name", "test"], input="y\n")
        
        assert result.exit_code == 0, result.output
        assert "Success" in result.stdout
        
        # Verify file creation? The command writes to applications/test/report.md
        # But we are in isolated_filesystem, so we check relative path
        # Note: applications folder is created relative to CWD.
        # Check output contains success message
