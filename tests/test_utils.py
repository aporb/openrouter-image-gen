"""Tests for utility functions."""

import sys
from pathlib import Path
import base64

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.utils import decode_base64_image, save_image, get_aspect_ratio_dimensions, truncate_prompt


def test_decode_base64_image():
    """Test base64 image decoding."""
    # Create a simple base64 encoded image
    test_data = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="

    result = decode_base64_image(test_data)

    assert result is not None
    assert len(result) > 0
    print("✓ Base64 decoding test passed")


def test_aspect_ratios():
    """Test all aspect ratio conversions."""
    ratios = ["1:1", "16:9", "9:16", "4:3", "3:2", "21:9", "2:3", "3:4", "4:5", "5:4"]

    for ratio in ratios:
        width, height = get_aspect_ratio_dimensions(ratio)
        assert width > 0 and height > 0
        assert width <= 1536 and height <= 1344

    print("✓ Aspect ratio test passed")


def test_truncate_prompt():
    """Test prompt truncation."""
    short_prompt = "Short prompt"
    long_prompt = "a" * 2000

    assert truncate_prompt(short_prompt) == short_prompt
    assert len(truncate_prompt(long_prompt)) == 1000
    assert truncate_prompt(long_prompt).endswith("...")

    print("✓ Prompt truncation test passed")


if __name__ == "__main__":
    print("Running utility tests...")
    test_decode_base64_image()
    test_aspect_ratios()
    test_truncate_prompt()
    print("\nAll utility tests passed!")
