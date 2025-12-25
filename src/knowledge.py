"""Knowledge base loader for models and prompts."""

import yaml
from pathlib import Path
from typing import List

from src.models import ModelInfo


def load_models() -> List[ModelInfo]:
    """Load model definitions from knowledge base."""
    models_dir = Path("knowledge/models")
    models = []

    if not models_dir.exists():
        return models

    for model_file in sorted(models_dir.glob("*.yaml")):
        with open(model_file, "r") as f:
            model_data = yaml.safe_load(f)
            models.append(ModelInfo(**model_data))

    return models


def load_prompt_templates() -> dict[str, str]:
    """Load prompt templates from knowledge base."""
    prompts_dir = Path("knowledge/prompts")
    templates = {}

    if not prompts_dir.exists():
        return templates

    for prompt_file in sorted(prompts_dir.glob("*.txt")):
        category = prompt_file.stem
        with open(prompt_file, "r") as f:
            templates[category] = f.read().strip()

    return templates


def get_model_by_id(model_id: str) -> ModelInfo | None:
    """Get model info by ID."""
    models = load_models()
    for model in models:
        if model.model_id == model_id:
            return model
    return None
