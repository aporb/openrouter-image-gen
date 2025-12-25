"""Data models for OpenRouter API requests and responses."""

from typing import List, Optional, Union
from pydantic import BaseModel, Field


class ImageConfig(BaseModel):
    """Configuration for image generation."""

    aspect_ratio: Optional[str] = Field(
        default=None,
        description="Aspect ratio (e.g., '16:9', '1:1')"
    )
    image_size: Optional[str] = Field(
        default=None,
        description="Image resolution size ('1K', '2K', '4K')"
    )


class ImageUrl(BaseModel):
    """Image URL data."""

    url: str = Field(description="Base64 data URL or direct URL")


class ContentItem(BaseModel):
    """A single content item (text or image) for multimodal messages."""

    type: str = Field(description="Content type ('text' or 'image_url')")
    text: Optional[str] = Field(default=None, description="Text content")
    image_url: Optional[ImageUrl] = Field(default=None, description="Image URL content")


class Message(BaseModel):
    """Chat message (supporting both text and multimodal content)."""

    role: str = Field(description="Message role ('user', 'assistant', 'system')")
    content: Union[str, List[ContentItem]] = Field(description="Message content (string or list of content items)")


class ImageGenerationRequest(BaseModel):
    """Request model for image generation."""

    model: str = Field(description="Model ID for image generation")
    messages: List[Message] = Field(description="List of messages")
    modalities: List[str] = Field(default=["image", "text"], description="Output modalities")
    image_config: Optional[ImageConfig] = Field(default=None, description="Image configuration")
    stream: bool = Field(default=False, description="Enable streaming")


class GeneratedImage(BaseModel):
    """Generated image data."""

    type: str = Field(default="image_url")
    image_url: ImageUrl


class AssistantMessage(BaseModel):
    """Assistant message with images."""

    role: str = Field(default="assistant")
    content: Optional[str] = Field(default=None)
    images: Optional[List[GeneratedImage]] = Field(default=None)


class Choice(BaseModel):
    """Response choice."""

    message: AssistantMessage


class ImageGenerationResponse(BaseModel):
    """Complete API response."""

    id: str
    object: str
    created: int
    model: str
    choices: List[Choice]


class ErrorDetail(BaseModel):
    """Error detail from API."""

    message: str
    type: Optional[str] = None
    code: Optional[str] = None


class ErrorResponse(BaseModel):
    """API error response."""

    error: ErrorDetail


class ModelInfo(BaseModel):
    """Model information from knowledge base."""

    model_id: str
    name: str
    description: str
    best_for: List[str]
    cost_estimate: str
    prompt_tips: List[str]
    input_modalities: List[str] = Field(default=["text"])
    output_modalities: List[str] = Field(default=["image"])
