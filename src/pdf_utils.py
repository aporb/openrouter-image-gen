"""PDF processing utilities for converting PDF pages to images."""

import base64
import os
from pathlib import Path
from typing import List, Tuple
import tempfile
from io import BytesIO

from PIL import Image
import fitz  # PyMuPDF


def convert_pdf_to_images_with_pymupdf(pdf_path: str, dpi: int = 144) -> List[Tuple[Image.Image, int]]:
    """Convert PDF pages to images using PyMuPDF.

    Args:
        pdf_path: Path to the PDF file
        dpi: Resolution for image conversion (default 144)

    Returns:
        List of tuples containing (PIL Image, page_number)
    """
    images = []

    # Open the PDF
    pdf_document = fitz.open(pdf_path)

    # Convert each page to an image
    for page_num in range(len(pdf_document)):
        page = pdf_document.load_page(page_num)

        # Set the zoom factor based on DPI (default 72 DPI in PDF)
        zoom = dpi / 72.0
        mat = fitz.Matrix(zoom, zoom)

        # Render page to image (pixmap)
        pix = page.get_pixmap(matrix=mat)

        # Convert pixmap to bytes and then to PIL Image
        img_data = pix.tobytes("png")
        img_stream = BytesIO(img_data)
        img = Image.open(img_stream)

        images.append((img, page_num + 1))  # Page numbers start from 1

    pdf_document.close()
    return images


def encode_image_to_base64(image: Image.Image, format: str = "JPEG") -> str:
    """Encode a PIL Image to base64 string.

    Args:
        image: PIL Image object
        format: Image format (default JPEG)

    Returns:
        Base64 encoded string of the image
    """
    buffer = BytesIO()
    image.save(buffer, format=format)
    img_bytes = buffer.getvalue()
    img_base64 = base64.b64encode(img_bytes).decode('utf-8')

    return img_base64


def process_pdf_for_vision(pdf_path: str, dpi: int = 144) -> List[dict]:
    """Process a PDF for vision models by converting each page to base64 images.

    Args:
        pdf_path: Path to the PDF file
        dpi: Resolution for image conversion (default 144)

    Returns:
        List of dictionaries containing page information:
        [
            {
                "page_number": int,
                "image_base64": str,
                "width": int,
                "height": int
            },
            ...
        ]
    """
    # First try with PyMuPDF
    try:
        import fitz
        images = convert_pdf_to_images_with_pymupdf(pdf_path, dpi)
    except ImportError:
        # Fallback to pdf2image if PyMuPDF is not available
        try:
            from pdf2image import convert_from_path
            images = []
            pil_images = convert_from_path(pdf_path, dpi=dpi)
            for i, img in enumerate(pil_images):
                images.append((img, i + 1))
        except ImportError:
            raise ImportError(
                "Either PyMuPDF (fitz) or pdf2image is required to process PDF files. "
                "Install with: pip install PyMuPDF or pip install pdf2image"
            )

    result = []
    for img, page_num in images:
        img_base64 = encode_image_to_base64(img, format="JPEG")
        result.append({
            "page_number": page_num,
            "image_base64": img_base64,
            "width": img.width,
            "height": img.height
        })

    return result