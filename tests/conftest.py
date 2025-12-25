import pytest
from unittest.mock import MagicMock, patch

@pytest.fixture
def mock_client_class():
    with patch('src.client.OpenRouterClient') as mock:
        yield mock

@pytest.fixture
def mock_session():
    with patch('requests.Session') as mock:
        session = MagicMock()
        mock.return_value = session
        yield session

@pytest.fixture
def sample_image_response():
    return {
        "id": "gen-123",
        "object": "list",
        "created": 1234567890,
        "model": "google/gemini-2.5-flash-image",
        "choices": [{
            "message": {
                "role": "assistant",
                "content": None,
                "images": [{"image_url": {"url": "data:image/png;base64,samplebase64"}}]
            }
        }]
    }
