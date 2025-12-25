"""Utility functions for image processing and file operations."""

import base64
import hashlib
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

from PIL import Image
import io


def decode_base64_image(data_url: str) -> Optional[bytes]:
    """Decode base64 data URL to image bytes."""
    if not data_url.startswith("data:image/"):
        return None

    # Split header and data
    header, data = data_url.split(",", 1)

    try:
        return base64.b64decode(data)
    except Exception:
        return None


def save_image(image_bytes: bytes, output_dir: Path, prompt: str) -> Tuple[Path, str]:
    """Save image bytes to file with unique name.

    Returns:
        Tuple of (file_path, filename)
    """
    # Create output directory if needed
    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    prompt_hash = hashlib.md5(prompt.encode()).hexdigest()[:8]

    # Detect image format
    img = Image.open(io.BytesIO(image_bytes))
    ext = img.format.lower() if img.format else "png"

    filename = f"img_{timestamp}_{prompt_hash}.{ext}"
    file_path = output_dir / filename

    # Save image
    img.save(file_path, format=img.format)

    return file_path, filename


def get_aspect_ratio_dimensions(aspect_ratio: str) -> Tuple[int, int]:
    """Get pixel dimensions for aspect ratio.

    Args:
        aspect_ratio: Aspect ratio string (e.g., '16:9', '1:1')

    Returns:
        Tuple of (width, height)
    """
    ratios = {
        "1:1": (1024, 1024),
        "2:3": (832, 1248),
        "3:2": (1248, 832),
        "3:4": (864, 1184),
        "4:3": (1184, 864),
        "4:5": (896, 1152),
        "5:4": (1152, 896),
        "9:16": (768, 1344),
        "16:9": (1344, 768),
        "21:9": (1536, 672),
    }

    return ratios.get(aspect_ratio, (1024, 1024))


def truncate_prompt(prompt: str, max_length: int = 1000) -> str:
    """Truncate prompt if too long."""
    if len(prompt) <= max_length:
        return prompt
    return prompt[:max_length-3] + "..."
