"""Tests for OpenRouter client."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch
import pytest

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.client import OpenRouterClient
from src.models import ImageGenerationRequest


def test_client_initialization_with_key():
    """Test client initialization with explicit key."""
    client = OpenRouterClient(api_key="test-key")
    assert client.api_key == "test-key"

def test_client_initialization_no_key_no_env():
    """Test client initialization fails without key."""
    with patch('src.config.settings.openrouter_api_key', None):
        with pytest.raises(ValueError, match="API key required"):
            OpenRouterClient()

def test_request_validation():
    """Test request model validation."""
    request = ImageGenerationRequest(
        model="test-model",
        messages=[{"role": "user", "content": "test"}],
        modalities=["image", "text"]
    )

    assert request.model == "test-model"
    assert len(request.messages) == 1
    assert "image" in request.modalities

def test_aspect_ratio_dimensions():
    """Test aspect ratio to dimensions conversion."""
    from src.utils import get_aspect_ratio_dimensions

    tests = [
        ("1:1", (1024, 1024)),
        ("16:9", (1344, 768)),
        ("9:16", (768, 1344)),
    ]

    for ratio, expected in tests:
        result = get_aspect_ratio_dimensions(ratio)
        assert result == expected, f"Expected {expected}, got {result}"

def test_generate_image_validation():
    """Test input validation for generation."""
    client = OpenRouterClient(api_key="test")
    
    # Empty prompt
    path, error, cost = client.generate_image("", "model")
    assert path is None
    assert "Prompt cannot be empty" in error
    
    # Empty model
    path, error, cost = client.generate_image("prompt", "")
    assert path is None
    assert "Model ID required" in error

@patch('requests.Session.post')
def test_generate_image_success(mock_post, sample_image_response):
    """Test successful image generation."""
    client = OpenRouterClient(api_key="test")
    
    # Mock response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = sample_image_response
    mock_response.headers = {}
    mock_post.return_value = mock_response
    
    # Mock decode and save to avoid file ops
    with patch('src.client.decode_base64_image') as mock_decode, \
         patch('src.client.save_image') as mock_save:
        
        mock_decode.return_value = b"fake-image-bytes"
        mock_save.return_value = (Path("output/test.png"), "test.png")
        
        path, error, cost = client.generate_image("test prompt", "test-model")
        
        assert path == Path("output/test.png")
        assert error is None

@patch('requests.Session.post')
def test_api_error_handling(mock_post):
    """Test API error handling."""
    client = OpenRouterClient(api_key="test")
    
    # Mock 401 response
    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_response.raise_for_status.side_effect = Exception("401 Client Error")
    mock_response.json.return_value = {"error": {"message": "Invalid key"}}
    mock_post.return_value = mock_response
    
    # We need request to raise HTTPError when raise_for_status is called
    # But specific handling in client uses try/except around raise_for_status?
    # No, it calls response.raise_for_status()
    
    from requests.exceptions import HTTPError
    error = HTTPError("401 Client Error")
    error.response = mock_response
    mock_response.raise_for_status.side_effect = error
    
    path, error_msg, cost = client.generate_image("test", "model")
    
    assert path is None
    assert "Invalid API key" in error_msg

if __name__ == "__main__":
    # Allow running with python directly
    pytest.main([__file__])