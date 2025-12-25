# OpenRouter Image Generator

A unified tool for generating images using the OpenRouter API. Provides both a powerful CLI and a beautiful local web interface with persistent storage for seamless image generation workflows.

![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## Features

### 🎨 Generation
- **8+ State-of-the-Art Models**: Access Gemini, Flux, GPT-5, Riverflow, and Seedream models
- **Text-to-Image**: Generate from prompts with full control
- **Image-to-Image**: Upload reference images and create variations
- **Batch Generation**: Generate 2-4 variations at once for quick iteration

### 💻 Dual Interface
- **CLI**: Typer-powered command line for scripting and automation
- **Web UI**: Streamlit interface with rich interactive features

### 📚 Knowledge Base
- **Model Definitions**: Curated YAML files with costs, tips, and capabilities
- **Prompt Templates**: Ready-to-use templates for cinematic, anime, logo, photorealistic, and digital art styles
- **Style Presets**: One-click configuration for common use cases

### ⚙️ Advanced Controls
- Aspect ratio (1:1, 16:9, 9:16, 4:3, 3:2, and more)
- Image resolution (1K, 2K, 4K for Gemini models)
- Negative prompts for excluding unwanted elements
- Seed support for reproducible results
- Estimated cost calculator before generation

### 💾 Persistent Storage
- **Prompt History**: Last 50 prompts automatically saved
- **Saved Prompts**: Favorite prompts with custom names
- **Gallery Index**: All generated images and metadata persisted locally
- **ZIP Export**: Download entire gallery at once

### 🖼️ Gallery Management
- Automatic metadata extraction (dimensions, format, size)
- Seed and cost tracking per image
- Individual and batch download
- Visual gallery with expandabale prompts

---

## Supported Models

| Model | Best For | Cost/Image | Input | Output |
|-------|----------|------------|-------|--------|
| Gemini 3 Pro Image Preview | Professional photography, text rendering | $0.008-0.015 | Text+Image | Image+Text |
| Gemini 2.5 Flash Image | Quick iterations, exploration | $0.001-0.003 | Text+Image | Image+Text |
| Flux 2 Pro | Photorealistic, complex compositions | $0.005-0.01 | Text | Image |
| Flux 2 Max | Ultra-high resolution, professional | $0.01-0.03 | Text | Image |
| GPT-5 Image | Instruction following, text rendering | $0.008-0.02 | Text+Image | Image+Text |
| GPT-5 Image Mini | Cost-effective, high-volume | $0.001-0.003 | Text+Image | Image+Text |
| Riverflow V2 Max | Artistic, creative styles | $0.004-0.008 | Text | Image |
| Seedream 4.5 | Anime, manga, character design | $0.002-0.005 | Text | Image |

---

## 🚀 Quick Start

### 1. Get Your API Key

Visit [OpenRouter Keys](https://openrouter.ai/keys) to get your free API key (starts with `sk-or-...`).

### 2. Install Dependencies

```bash
cd /Users/amynporb/Documents/hostinger/openrouter-image-gen
pip install -r requirements.txt
```

### 3. Configure API Key

```bash
cp .env.example .env
# Edit .env and add: OPENROUTER_API_KEY=your-key-here
```

### 4. Start Generating

**Web UI (Recommended):**
```bash
streamlit run web/app.py
```
Opens at `http://localhost:8501` with full UI features.

**CLI - Interactive:**
```bash
python cli/main.py interactive
```

**CLI - Direct:**
```bash
python cli/main.py generate --model "google/gemini-2.5-flash-image" --prompt "a beautiful sunset"
```

---

## Web UI Guide

### Sidebar Configuration

The sidebar provides all generation controls:

**API Key**
- Enter key directly (session-only) or via `.env` file (persistent)

**Model Selection**
- Choose from 8+ models with cost estimates
- View model details: description, best use cases, prompt tips

**Estimated Cost**
- Real-time cost per image based on selected model
- Batch mode shows total estimated cost

**Batch Generation**
- Enable to generate 2-4 variations at once
- Each variation gets a unique seed automatically

**Prompt History**
- Dropdown of last 20 prompts
- One-click to reuse previous prompts
- Clear history button

**Saved Prompts**
- Save favorite prompts with custom names
- Load saved prompts instantly
- Delete unwanted saved prompts

**Style Presets**
- Cinematic Portrait
- Anime Art
- Minimal Logo
- Digital Art
- Product Shot

Auto-applies aspect ratio, negative prompts, and prompt suffixes.

**Image-to-Image**
- Upload reference image (PNG, JPG, WEBP)
- Adjust variation strength slider
- Generate variations based on your image

**Advanced Parameters**
- Aspect ratio selection
- Image size (Gemini models: 1K, 2K, 4K)
- Seed for reproducibility

### Main Area

1. Enter your prompt
2. Click "Generate Image" (or "Generate Images" for batch)
3. Watch real-time progress (4 stages)
4. View result card with metadata
5. Download individual images or batch ZIP

### Gallery

All generated images are saved to the persistent gallery:
- Sorted by generation time
- Shows model, cost, dimensions, seed
- Expandable prompts
- Individual download buttons
- "Download All as ZIP" for batch export

---

## CLI Usage

### Interactive Mode

Guided menu-driven generation:

```bash
python cli/main.py interactive
```

Follow the prompts to:
1. Browse and select models
2. Choose or customize prompt templates
3. Configure parameters
4. Generate and view results

### Direct Mode

Scriptable generation with arguments:

```bash
python cli/main.py generate \
  --model "google/gemini-2.5-flash-image" \
  --prompt "A futuristic city at sunset with neon lights" \
  --aspect-ratio "16:9" \
  --image-size "2K" \
  --negative "blurry, distorted, low quality" \
  --seed 42
```

### CLI Options

| Option | Short | Description | Example |
|--------|-------|-------------|---------|
| `--model` | `-m` | Model ID | `--model "flux-2-pro"` |
| `--prompt` | `-p` | Text prompt | `--prompt "a beautiful landscape"` |
| `--negative` | `-n` | Negative prompt | `--negative "blurry, ugly"` |
| `--aspect-ratio` | `-a` | Aspect ratio | `--aspect-ratio "16:9"` |
| `--image-size` | `-s` | Resolution (Gemini) | `--image-size "4K"` |
| `--seed` | - | Random seed | `--seed 12345` |

### Utility Commands

```bash
# List available models
python cli/main.py models

# List prompt templates
python cli/main.py prompts

# Show version
python cli/main.py version

# Help
python cli/main.py --help
```

---

## Project Structure

```
openrouter-image-gen/
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── pyproject.toml            # Project configuration
│
├── src/                      # Core application code
│   ├── __init__.py           # Package init
│   ├── client.py             # OpenRouter API client
│   ├── config.py             # Settings (pydantic-settings)
│   ├── knowledge.py          # Model/template loaders
│   ├── models.py             # Pydantic data models
│   └── utils.py              # Image processing utilities
│
├── cli/                      # Command-line interface
│   ├── __init__.py
│   ├── main.py               # Typer app entry point
│   ├── direct.py             # Direct generation mode
│   └── interactive.py        # Interactive menu mode
│
├── web/                      # Streamlit web interface
│   ├── __init__.py
│   ├── app.py                # Main Streamlit application
│   └── data/                 # Persistent JSON storage
│       ├── prompt_history.json
│       ├── saved_prompts.json
│       └── gallery_index.json
│
├── knowledge/                # Knowledge base
│   ├── models/               # YAML model definitions
│   │   ├── flux-2-pro.yaml
│   │   ├── flux-2-max.yaml
│   │   ├── gemini-3-pro-image.yaml
│   │   ├── gemini-2.5-flash-image.yaml
│   │   ├── gpt-5-image.yaml
│   │   ├── gpt-5-image-mini.yaml
│   │   ├── riverflow-v2-max.yaml
│   │   └── seedream-4.5.yaml
│   ├── prompts/              # Prompt templates
│   │   ├── anime.txt
│   │   ├── cinematic.txt
│   │   ├── digital-art.txt
│   │   ├── logo-design.txt
│   │   └── photorealistic.txt
│   └── resources/
│
├── output/                   # Generated images (auto-created)
├── tests/                    # Test suite
│   ├── test_client.py
│   └── test_utils.py
│
└── .venv/                    # Virtual environment
```

---

## Knowledge Base

### Adding a New Model

Create `knowledge/models/your-model.yaml`:

```yaml
model_id: provider/model-name
name: Human Readable Name
description: Description of what this model excels at
best_for:
  - use case 1
  - use case 2
cost_estimate: $0.001-0.005 per image
prompt_tips:
  - Tip for better results
  - Another helpful tip
input_modalities: [text]       # or [text, image]
output_modalities: [image]     # or [image, text]
```

### Adding a Prompt Template

Create `knowledge/prompts/your-style.txt`:

```markdown
# Your Style Name

Brief description of this style.

## Template
[SUBJECT], [STYLE] style, [DETAILS], highly detailed

## Examples

Example prompt 1 with this style
Example prompt 2 with this style
```

---

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENROUTER_API_KEY` | Yes | Your OpenRouter API key |

### Storage Locations

| Data | Location | Format |
|------|----------|--------|
| Generated images | `output/` | PNG/JPG |
| Prompt history | `web/data/prompt_history.json` | JSON |
| Saved prompts | `web/data/saved_prompts.json` | JSON |
| Gallery index | `web/data/gallery_index.json` | JSON |

---

## Troubleshooting

### Invalid API Key
```
Error: Invalid API key
```
- Verify key in `.env` file
- Check for extra spaces or quotes
- Ensure key has sufficient credits

### Rate Limit Exceeded
```
Error: Rate limit exceeded
```
- Wait a few minutes
- Use cheaper models for testing
- Check OpenRouter account limits

### Import Errors
Run from project root:
```bash
python -m cli.main interactive
streamlit run web/app.py
```

### Module Not Found
```bash
pip install -r requirements.txt
```

---

## Development

### Run Tests
```bash
python tests/test_utils.py
python tests/test_client.py
```

### Add New Features
- **CLI**: Modify `cli/` directory
- **Web UI**: Modify `web/app.py`
- **Core logic**: Modify `src/client.py`
- **Models**: Add YAML to `knowledge/models/`
- **Templates**: Add TXT to `knowledge/prompts/`

---

## License

MIT License - free for personal and commercial use.

---

## Credits

- [OpenRouter API](https://openrouter.ai/) - Unified AI model access
- [Typer](https://typer.tiangolo.com/) - CLI framework
- [Streamlit](https://streamlit.io/) - Web UI framework
- [Pydantic](https://pydantic.dev/) - Data validation

---

Made with ❤️ for the AI community
