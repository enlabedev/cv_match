import pytest
from unittest.mock import MagicMock
from src.schemas import CVDocument, JobDescription, RewriteOutput
from src.services import CVService
from src.ai import AIProvider

@pytest.fixture
def mock_ai_provider():
    provider = MagicMock(spec=AIProvider)
    return provider

@pytest.fixture
def mock_exporter():
    return MagicMock()

@pytest.fixture
def cv_doc():
    return CVDocument(
        raw_markdown="Valid CV content sufficient length for testing schema validation.",
        source_path="cv.md"
    )

@pytest.fixture
def job_doc():
    return JobDescription(text="Job Description content here", source_path="job.txt")

def test_process_match_calls_ai_correctly(mock_ai_provider, cv_doc, job_doc):
    # Arrange
    mock_ai_provider.generate.return_value = "# Match Report\nScore: 90"
    service = CVService(ai_provider=mock_ai_provider)
    
    # Act
    result = service.process_match(cv_doc, job_doc)
    
    # Assert
    assert result == "# Match Report\nScore: 90"
    mock_ai_provider.generate.assert_called_once()
    call_args = mock_ai_provider.generate.call_args[0][0]
    assert "Job Description content here" in call_args
    assert "Valid CV content" in call_args

def test_process_rewrite_parses_split_output(mock_ai_provider, cv_doc, job_doc):
    # Arrange
    mock_response = "New CV Content\n---SPLIT---\n# Change Log\n- Changed x"
    mock_ai_provider.generate.return_value = mock_response
    service = CVService(ai_provider=mock_ai_provider)
    
    # Act
    result = service.process_rewrite(cv_doc, job_doc)
    
    # Assert
    assert isinstance(result, RewriteOutput)
    assert result.tailored_markdown == "New CV Content"
    assert result.diff_log == "# Change Log\n- Changed x"

def test_process_rewrite_handles_malformed_output(mock_ai_provider, cv_doc, job_doc):
    # Arrange
    mock_response = "Just one chunk without split"
    mock_ai_provider.generate.return_value = mock_response
    service = CVService(ai_provider=mock_ai_provider)
    
    # Act
    result = service.process_rewrite(cv_doc, job_doc)
    
    # Assert
    assert result.tailored_markdown == mock_response
    assert "Parsing failed" in result.diff_log
