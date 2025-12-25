# Porbanderwala Cloud Image Generation Guide

This guide explains how to generate all visual assets for the Porbanderwala Cloud project using the OpenRouter image generation pipeline.

## Quick Start

### Option 1: Automated Batch Generation

```bash
cd /Users/amynporb/Documents/hostinger/openrouter-image-gen

# Generate all assets (may take a while)
python generate_porbanderwala_assets.py

# Generate with API key
python generate_porbanderwala_assets.py --api-key YOUR_API_KEY

# Limit to first 5 for testing
python generate_porbanderwala_assets.py --limit 5

# Generate manifest only (no API calls)
python generate_porbanderwala_assets.py --manifest-only
```

### Option 2: Individual Prompt Generation

```bash
# Using the CLI direct mode
python -m cli.direct \
  --model "google/gemini-3-pro-image-preview" \
  --prompt "Your prompt here" \
  --aspect-ratio "16:9" \
  --image-size "1K"
```

### Option 3: Interactive Mode

```bash
python -m cli.main interactive
```

## Prerequisites

1. **API Key**: Set your OpenRouter API key
   ```bash
   export OPENROUTER_API_KEY="your-api-key-here"
   ```

   Or create a `.env` file:
   ```bash
   cp .env.example .env
   # Edit .env and add your API key
   ```

2. **Dependencies**: Install required packages
   ```bash
   pip install -r requirements.txt
   ```

## Output Structure

Generated images are organized in:

```
output/porbanderwala/
├── manifest.json          # Complete generation log
├── summary.txt            # Text summary of results
├── batch_commands.sh      # CLI commands for regeneration
├── by-category/
│   ├── branding/
│   ├── services/
│   ├── diagrams/
│   ├── marketing/
│   ├── documentation/
│   ├── social-media/
│   └── print/
├── architecture-diagram.png
├── caddy-icon.png
├── authelia-icon.png
├── [all other images...]
└── [numbered by generation order]
```

## Prompts Reference

All prompts are documented in:

- **`/prompts/20251214-text-to-image-prompts.md`** - Full prompt guide with detailed descriptions
- **`/prompts/prompts_manifest.json`** - Structured JSON with all prompts and metadata

### Prompt Categories

| Category | Count | Description |
|----------|-------|-------------|
| Branding | 5 | Logo, color palette, theme preview |
| Services | 12 | All Docker service icons |
| Diagrams | 7 | Architecture, network, flow diagrams |
| Documentation | 5 | Quick start, troubleshooting |
| Use Cases | 4 | Feature illustrations |
| Onboarding | 3 | User journey, setup storyboard |
| Marketing | 4 | Hero, features, comparison |
| Social Media | 4 | Twitter, GitHub, YouTube, LinkedIn |
| Print | 4 | Business cards, stickers, posters |
| Emergencies | 3 | Quick emergency prompts |

**Total: 52 prompts**

## Model Recommendations

| Model | Best For | Cost |
|-------|----------|------|
| `google/gemini-3-pro-image-preview` | Professional photography, text rendering | $0.008-0.015 |
| `google/gemini-2.5-flash-image` | Quick iterations, testing | $0.001-0.003 |
| `black-forest-labs/flux.2-pro` | Photorealistic, complex compositions | $0.005-0.01 |
| `black-forest-labs/flux.2-max` | Ultra-high resolution, print | $0.01-0.03 |

The batch script defaults to `google/gemini-3-pro-image-preview` for best quality.

## Aspect Ratio Guide

| Use Case | Aspect Ratio | Example |
|----------|--------------|---------|
| Standard illustrations | 16:9 | Most diagrams, hero images |
| Icons | 1:1 | Service icons, logos |
| Social headers | 3:1 | Twitter, GitHub banners |
| YouTube thumbnails | 16:9 | Video thumbnails |
| Posters | 2:3 | Large format prints |
| Business cards | 1.75:1 | 3.5" x 2" cards |

## Style Guidelines

All images follow the Porbanderwala Cloud brand:

- **Background**: Dark slate `#1E293B`
- **Primary Accent**: Electric blue `#3B82F6`
- **Secondary Accent**: Slate `#64748B`
- **AI/Tech Accent**: Purple `#8B5CF6`
- **Style**: Modern flat with subtle depth
- **Lighting**: Soft glow effects

## Troubleshooting

### Rate Limiting
If you hit rate limits, reduce parallel workers:
```bash
python generate_porbanderwala_assets.py --workers 1
```

### API Errors
The script includes automatic retry (3 attempts) with exponential backoff.

### Invalid Prompts
Check `manifest.json` for failed generations and their error messages.

## Batch File Commands

After running the generator, you can re-run individual images:

```bash
# List all generated images
cat output/porbanderwala/summary.txt

# Re-run specific category
python generate_porbanderwala_assets.py --limit 5
```

## Estimated Costs

Using Gemini 3 Pro Image Preview at ~$0.01/image:
- **All 52 images**: ~$0.52
- **First 10 (test)**: ~$0.10
- **Branding + Services (16)**: ~$0.16

## Best Practices

1. **Start with limit**: Test with `--limit 5` before full batch
2. **Check manifest**: Review `manifest.json` for failed generations
3. **Manual review**: Some prompts may need refinement after seeing results
4. **Backup originals**: Keep generated images before making modifications
5. **Version control**: Consider tracking asset versions in Git

## Support

For issues with:
- **API keys**: Check OpenRouter dashboard
- **Script errors**: Review error messages in manifest.json
- **Image quality**: Adjust prompts using the style guide

---

*Generated: December 2025*  
*Project: Porbanderwala Cloud Self-Hosted AI Infrastructure*
