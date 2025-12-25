# OpenRouter Image Generation Knowledge Base

This folder contains curated resources to help you get the most out of image generation through OpenRouter.

## Model Definitions (`knowledge/models/`)

Each YAML file defines a recommended image generation model with:
- **model_id**: The OpenRouter model identifier
- **name**: Human-readable model name
- **description**: What the model excels at
- **best_for**: Tags indicating ideal use cases
- **cost_estimate**: Approximate cost per generation
- **prompt_tips**: Specific advice for getting good results
- **input_modalities**: What inputs the model accepts (text, image)
- **output_modalities**: What the model produces (image, text)

### Available Models

| Model | Best For | Cost |
|--------|-----------|-------|
| Gemini 3 Pro Image Preview | Professional photography, text rendering | $0.008-0.015 |
| Gemini 2.5 Flash Image | Quick iterations, concept exploration | $0.001-0.003 |
| Flux 2 Pro | Photorealistic, complex compositions | $0.005-0.01 |
| GPT-5 Image | Instruction following, text rendering | $0.008-0.02 |
| GPT-5 Image Mini | Cost-effective, high-volume | $0.001-0.003 |
| Flux 2 Max | Ultra-high resolution, professional | $0.01-0.03 |
| Riverflow V2 Max | Artistic, creative styles | $0.004-0.008 |
| Seedream 4.5 | Anime, manga, character design | $0.002-0.005 |

## Prompt Templates (`knowledge/prompts/`)

Ready-to-use prompt templates organized by style:

- **cinematic.txt**: Movie-quality, dramatic imagery
- **anime.txt**: Anime, manga, Japanese-inspired artwork
- **logo-design.txt**: Professional logo and brand marks
- **photorealistic.txt**: Hyper-realistic, photograph-like images
- **digital-art.txt**: Creative digital artwork and illustrations

## Official Resources

### OpenRouter Documentation
- [Official OpenRouter Docs](https://openrouter.ai/docs)
- [Image Generation Guide](https://openrouter.ai/docs/guides/overview/multimodal/image-generation)
- [API Reference](https://openrouter.ai/docs/api)

### Prompting Guides
- [OpenAI Prompt Engineering Guide](https://platform.openai.com/docs/guides/prompt-engineering)
- [Midjourney Prompting Guide](https://docs.midjourney.com/docs/prompts-overview)

### Community Resources
- [r/StableDiffusion](https://reddit.com/r/StableDiffusion) - Prompt sharing and tips
- [Lexica.art](https://lexica.art) - Prompt gallery
- [PromptBase](https://promptbase.com) - Community prompt library

## Contributing

To add a new model:
1. Create a YAML file in `knowledge/models/` following the existing format
2. Test the model to verify capabilities
3. Document specific prompt tips

To add a new prompt template:
1. Create a `.txt` file in `knowledge/prompts/`
2. Include clear examples showing how to use the template
3. Use [PLACEHOLDER] syntax for variable substitution

## Tips for Better Results

1. **Be Specific**: Detailed prompts produce better results
2. **Use Style Keywords**: Words like "cinematic", "photorealistic", "anime" guide the model
3. **Specify Lighting**: "golden hour", "studio lighting", "neon" dramatically affect mood
4. **Include Technical Details**: Camera angles, lens types, resolution settings help
5. **Iterate**: Use the same model with slight prompt variations
6. **Use Negative Prompts**: Specify what to exclude (e.g., "blurry", "distorted")
