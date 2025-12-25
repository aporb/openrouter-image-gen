# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

OpenRouter Image Generator - A Python tool for generating images via the OpenRouter API with CLI and web interfaces. Uses Pydantic v2 for data validation.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt
pip install -e .              # Editable install with CLI entry point

# Run CLI
python -m cli.main --help
python -m cli.main interactive             # Interactive mode
python -m cli.main generate -m "google/gemini-2.5-flash-image" -p "prompt"

# Run Web UI
streamlit run web/app.py

# Run tests
pytest tests/ -v
python tests/test_client.py   # Direct execution also works
python tests/test_utils.py
```

## Architecture

**Core (`src/`):**
- `client.py` - `OpenRouterClient` class with `generate_image()` and `extract_text_from_image()` methods. Makes requests to `https://openrouter.ai/api/v1/chat/completions` with `modalities: ["image", "text"]`.
- `config.py` - Pydantic v2 settings loading `OPENROUTER_API_KEY` from `.env`
- `models.py` - Pydantic models for API request/response (`ImageGenerationRequest`, `ImageGenerationResponse`, `ModelInfo`)
- `knowledge.py` - Loads model YAML definitions and prompt templates from `knowledge/` directory

**CLI (`cli/`):**
- `main.py` - Typer app with commands: `interactive`, `generate`, `pdf_extract`, `models`, `prompts`, `version`
- `direct.py` - Direct generation mode implementation
- `interactive.py` - Menu-driven interactive mode

**Web (`web/`):**
- `app.py` - Streamlit application (large file, ~940 lines)
- `data/` - JSON persistence for prompts and gallery

**Knowledge Base (`knowledge/`):**
- `models/*.yaml` - Model definitions with ID, costs, capabilities
- `prompts/*.txt` - Style templates (anime, cinematic, etc.)

## Key Patterns

**Image Generation Flow:**
1. Build messages array with prompt (and optional reference image as base64)
2. POST to `/chat/completions` with `modalities: ["image", "text"]`
3. Parse response, extract base64 image from `choices[0].message.images[0].image_url.url`
4. Decode and save to `output/` directory

**Adding Models:** Create YAML in `knowledge/models/` with: `model_id`, `name`, `description`, `best_for`, `cost_estimate`, `input_modalities`, `output_modalities`

**Adding Prompts:** Create TXT in `knowledge/prompts/` with markdown format including template and examples

## Known Issues

See `DOCS/NEXT_STEPS.md` for current bugs and fixes needed, including:
- Import path issues in `client.py:271` and `tests/test_client.py:42`
- Pydantic v2 config syntax in `config.py`
- Missing deps in pyproject.toml (PyMuPDF, pdf2image)
