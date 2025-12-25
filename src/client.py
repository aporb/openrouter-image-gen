"""Core OpenRouter API client for image generation and vision processing."""

import time
from typing import List, Optional
from pathlib import Path

import requests

from src.config import settings
from src.models import (
    ImageGenerationRequest,
    ImageGenerationResponse,
    ModelInfo,
    ErrorResponse,
    Message,
    ContentItem,
    ImageUrl
)
from src.utils import decode_base64_image, save_image


class OpenRouterClient:
    """Client for interacting with OpenRouter image generation API."""

    BASE_URL = "https://openrouter.ai/api/v1"

    def __init__(self, api_key: Optional[str] = None):
        """Initialize client.

        Args:
            api_key: OpenRouter API key (defaults to env var)
        """
        self.api_key = api_key or settings.openrouter_api_key
        if not self.api_key:
            raise ValueError("API key required. Set OPENROUTER_API_KEY env var or pass api_key parameter.")

        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://openrouter-image-gen.local",
            "X-Title": "OpenRouter Image Generator",
        })

    def generate_image(
        self,
        prompt: str,
        model: str,
        aspect_ratio: Optional[str] = None,
        image_size: Optional[str] = None,
        negative_prompt: Optional[str] = None,
        seed: Optional[int] = None,
        reference_image: Optional[str] = None,
    ) -> tuple[Optional[Path], Optional[str], Optional[float]]:
        """Generate an image.

        Args:
            prompt: Text prompt for image generation
            model: Model ID to use
            aspect_ratio: Aspect ratio (e.g., '16:9')
            image_size: Image size ('1K', '2K', '4K')
            negative_prompt: Negative prompt content
            seed: Random seed for reproducibility
            reference_image: Base64 encoded image for image-to-image generation

        Returns:
            Tuple of (file_path, error_message, cost)
        """
        if not prompt or not prompt.strip():
            return None, "Prompt cannot be empty", None
        if not model or not model.strip():
            return None, "Model ID required", None

        # Build messages
        if reference_image:
            # Image-to-image: include image and prompt in same message
            messages = [{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": reference_image}
                    }
                ]
            }]
        else:
            # Text-to-image
            messages = [{"role": "user", "content": prompt}]
            if negative_prompt:
                messages.append({"role": "user", "content": f"Negative: {negative_prompt}"})

        # Build request
        request_data = {
            "model": model,
            "messages": messages,
            "modalities": ["image", "text"],
        }

        # Add optional image config
        image_config = {}
        if aspect_ratio:
            image_config["aspect_ratio"] = aspect_ratio
        if image_size:
            image_config["image_size"] = image_size

        if image_config:
            request_data["image_config"] = image_config

        # Add seed if provided
        if seed is not None:
            request_data["seed"] = seed

        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.session.post(
                    f"{self.BASE_URL}/chat/completions",
                    json=request_data,
                    timeout=120,
                )

                if response.status_code == 429:
                    wait_time = 2 ** attempt
                    time.sleep(wait_time)
                    continue

                # Check for cost in headers
                cost = None
                if "x-prompt-caching" in response.headers:
                    # Approximate cost estimation
                    cost = 0.001  # Base cost placeholder

                response.raise_for_status()
                data = response.json()

                # Check for error response
                if "error" in data:
                    error_response = ErrorResponse(**data)
                    return None, f"API Error: {error_response.error.message}", cost

                # Parse response
                result = ImageGenerationResponse(**data)

                # Extract image
                if not result.choices or not result.choices[0].message.images:
                    return None, "No image generated", cost

                image_data = result.choices[0].message.images[0]
                image_url = image_data.image_url.url

                # Decode and save
                image_bytes = decode_base64_image(image_url)
                if not image_bytes:
                    return None, "Failed to decode image", cost

                # Save to output directory
                output_dir = Path("output")
                file_path, filename = save_image(image_bytes, output_dir, prompt)

                return file_path, None, cost

            except requests.exceptions.Timeout:
                return None, "Request timed out", None
            except requests.exceptions.HTTPError as e:
                # Try to parse error response from API
                try:
                    error_data = e.response.json()
                    if "error" in error_data:
                        error_response = ErrorResponse(**error_data)
                        error_msg = f"API Error ({e.response.status_code}): {error_response.error.message}"
                    else:
                        error_msg = f"HTTP error ({e.response.status_code}): {e.response.text}"
                except Exception:
                    error_msg = f"HTTP error ({e.response.status_code}): {e}"

                if e.response.status_code == 401:
                    return None, f"Invalid API key: {error_msg}", None
                elif e.response.status_code == 429:
                    # If we are here, it means we didn't continue loop (shouldn't happen if logic is correct, 
                    # but status_code check above handles it. raise_for_status raises HTTPError)
                    # Actually raise_for_status raises 429 too.
                    # My logic: 
                    # if 429: sleep, continue.
                    # response.raise_for_status() -> raises if 4xx/5xx.
                    # So if 429 was NOT handled by continue (e.g. max retries reached or something?), 
                    # actually the loop logic handles 429.
                    # If we fall through to raise_for_status, it's not 429 OR it's 429 but we decided to raise?
                    # Wait, if 429, we 'continue'. So we go to next iteration.
                    # If last iteration and 429? We 'continue', loop finishes.
                    # Then we need to return error.
                    pass
                
                # If we are here, it's an error other than 429 that we didn't retry, or we are out of retries.
                # However, the loop structure needs to handle the "exhausted retries" case.
                
                # If I use 'continue', I go to next iteration.
                # If loop finishes without returning, I need to handle that.
                
                return None, error_msg, None

            except requests.exceptions.RequestException as e:
                 # Network errors etc.
                if attempt == max_retries - 1:
                    return None, f"Error: {e}", None
                # Optional: backoff for network errors too?
                time.sleep(1)
            except Exception as e:
                return None, f"Error: {e}", None
        
        return None, "Max retries exceeded", None

    def extract_text_from_image(
        self,
        image_data: str,
        prompt: str = "Extract all text from this image. Return only the text content without any additional descriptions.",
        model: str = "qwen/qwen3-vl-32b-instruct",
        max_tokens: int = 4000,
        temperature: float = 0.1,
    ) -> tuple[Optional[str], Optional[str], Optional[float]]:
        """Extract text from an image using vision models.

        Args:
            image_data: Base64 encoded image data or image URL
            prompt: Prompt to guide the text extraction
            model: Vision model ID to use
            max_tokens: Maximum tokens for response
            temperature: Response randomness (0-1)

        Returns:
            Tuple of (extracted_text, error_message, cost)
        """
        # Build multimodal message
        if image_data.startswith("http://") or image_data.startswith("https://"):
            # Image URL
            content_items = [
                {"type": "image_url", "image_url": {"url": image_data}},
                {"type": "text", "text": prompt}
            ]
        else:
            # Base64 encoded image
            content_items = [
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}},
                {"type": "text", "text": prompt}
            ]

        # Build request (no modalities param needed for vision/OCR - that's for image generation)
        request_data = {
            "model": model,
            "messages": [{"role": "user", "content": content_items}],
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        try:
            response = self.session.post(
                f"{self.BASE_URL}/chat/completions",
                json=request_data,
                timeout=120,
            )

            # Check for cost in headers
            cost = None
            if "x-prompt-caching" in response.headers:
                # Approximate cost estimation
                cost = 0.001  # Base cost placeholder

            response.raise_for_status()
            data = response.json()

            # Check for error response
            if "error" in data:
                error_response = ErrorResponse(**data)
                return None, f"API Error: {error_response.error.message}", cost

            # Extract text response
            if "choices" in data and len(data["choices"]) > 0:
                text_content = data["choices"][0]["message"]["content"]
                return text_content, None, cost
            else:
                return None, "No text content returned from model", cost

        except requests.exceptions.Timeout:
            return None, "Request timed out", None
        except requests.exceptions.HTTPError as e:
            # Try to parse error response from API
            try:
                error_data = e.response.json()
                if "error" in error_data:
                    error_response = ErrorResponse(**error_data)
                    error_msg = f"API Error ({e.response.status_code}): {error_response.error.message}"
                else:
                    error_msg = f"HTTP error ({e.response.status_code}): {e.response.text}"
            except Exception:
                error_msg = f"HTTP error ({e.response.status_code}): {e}"

            if e.response.status_code == 401:
                return None, f"Invalid API key: {error_msg}", None
            elif e.response.status_code == 429:
                return None, f"Rate limit exceeded: {error_msg}", None
            else:
                return None, error_msg, None
        except Exception as e:
            return None, f"Error: {e}", None

    def list_models(self) -> List[ModelInfo]:
        """List available image generation models.

        Returns cached model list from knowledge base.
        """
        from src.knowledge import load_models

        return load_models()