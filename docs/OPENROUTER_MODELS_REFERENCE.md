# OpenRouter Models Reference

**Generated:** December 25, 2025
**Total Models Available:** 353

---

## Table of Contents

1. [Image Generation Models](#image-generation-models)
2. [Vision Models (Image Input)](#vision-models-image-input)
3. [Model Comparison Tables](#model-comparison-tables)
4. [Recommendations](#recommendations)
5. [Knowledge Base Status](#knowledge-base-status)

---

## Image Generation Models

These models can **generate images** (have 'image' in output modalities).

| Model ID | Name | Context | Input | Output | Prompt Price | Completion Price |
|----------|------|---------|-------|--------|--------------|------------------|
| `google/gemini-3-pro-image-preview` | Gemini 3 Pro Image Preview (Nano Banana Pro) | 65,536 | image, text | image, text | $0.0020/1K | $0.0120/1K |
| `google/gemini-2.5-flash-image` | Gemini 2.5 Flash Image (Nano Banana) | 32,768 | image, text | image, text | $0.0003/1K | $0.0025/1K |
| `openai/gpt-5-image` | GPT-5 Image | 400,000 | image, text, file | image, text | $0.0100/1K | $0.0100/1K |
| `openai/gpt-5-image-mini` | GPT-5 Image Mini | 400,000 | file, image, text | image, text | $0.0025/1K | $0.0020/1K |
| `black-forest-labs/flux.2-pro` | Flux 2 Pro | - | text | image | $0.005-0.01/img | - |
| `black-forest-labs/flux.2-max` | Flux 2 Max | - | text | image | $0.01-0.03/img | - |
| `riverflow/riverflow-v2-max` | Riverflow V2 Max | - | text | image | $0.004-0.008/img | - |
| `bytedance-seed/seedream-4.5` | Seedream 4.5 | - | text | image | $0.002-0.005/img | - |

**Vision/OCR Model:**
| `qwen/qwen3-vl-32b-instruct` | Qwen3 VL 32B Instruct | 131,072 | image, text | text | $0.00015/1K | $0.0006/1K |

### Detailed Model Information

---

### Google: Gemini 3 Pro Image Preview (Nano Banana Pro)

**Model ID:** `google/gemini-3-pro-image-preview`

**Description:**
Nano Banana Pro is Google's most advanced image-generation and editing model, built on Gemini 3 Pro. It extends the original Nano Banana with significantly improved multimodal reasoning, real-world grounding, and high-fidelity visual synthesis. The model generates context-rich graphics, from infographics and diagrams to cinematic composites, and can incorporate real-time information via Search grounding.

Key features:
- Industry-leading text rendering in images (including long passages and multilingual layouts)
- Consistent multi-image blending
- Accurate identity preservation across up to five subjects
- Fine-grained creative controls (localized edits, lighting/focus adjustments, camera transformations)
- Support for 2K/4K outputs and flexible aspect ratios

**Specifications:**
| Property | Value |
|----------|-------|
| Context Length | 65,536 tokens |
| Max Completion Tokens | 32,768 |
| Input Modalities | image, text |
| Output Modalities | image, text |

**Pricing:**
| Type | Cost |
|------|------|
| Prompt | $0.002 / 1K tokens |
| Completion | $0.012 / 1K tokens |
| Image Generation | $0.067 / image |

**Best For:**
- Professional-grade design
- Product visualization
- Storyboarding
- Complex multi-element compositions
- Text-heavy images and infographics

**Supported Parameters:** `include_reasoning`, `max_tokens`, `reasoning`, `response_format`, `seed`, `structured_outputs`, `temperature`, `top_p`

---

### OpenAI: GPT-5 Image Mini

**Model ID:** `openai/gpt-5-image-mini`

**Description:**
GPT-5 Image Mini combines OpenAI's advanced language capabilities, powered by GPT-5 Mini, with GPT Image 1 Mini for efficient image generation. This natively multimodal model features superior instruction following, text rendering, and detailed image editing with reduced latency and cost.

**Specifications:**
| Property | Value |
|----------|-------|
| Context Length | 400,000 tokens |
| Max Completion Tokens | 128,000 |
| Input Modalities | file, image, text |
| Output Modalities | image, text |

**Pricing:**
| Type | Cost |
|------|------|
| Prompt | $0.0025 / 1K tokens |
| Completion | $0.002 / 1K tokens |

**Best For:**
- High-volume image generation
- Cost-effective production
- Applications requiring both image generation and text processing
- Batch processing workloads

**Supported Parameters:** `frequency_penalty`, `include_reasoning`, `logit_bias`, `logprobs`, `max_tokens`, `presence_penalty`, `reasoning`, `response_format`, `seed`, `stop`, `structured_outputs`, `temperature`, `tool_choice`, `tools`, `top_p`

---

### OpenAI: GPT-5 Image

**Model ID:** `openai/gpt-5-image`

**Description:**
GPT-5 Image combines OpenAI's GPT-5 model with state-of-the-art image generation capabilities. It offers major improvements in reasoning, code quality, and user experience while incorporating GPT Image 1's superior instruction following, text rendering, and detailed image editing.

**Specifications:**
| Property | Value |
|----------|-------|
| Context Length | 400,000 tokens |
| Max Completion Tokens | 128,000 |
| Input Modalities | image, text, file |
| Output Modalities | image, text |

**Pricing:**
| Type | Cost |
|------|------|
| Prompt | $0.01 / 1K tokens |
| Completion | $0.01 / 1K tokens |

**Best For:**
- Complex instruction following
- High-quality text rendering in images
- Detailed image editing
- Brand-consistent visual generation

**Supported Parameters:** `frequency_penalty`, `include_reasoning`, `logit_bias`, `logprobs`, `max_tokens`, `presence_penalty`, `reasoning`, `response_format`, `seed`, `stop`, `structured_outputs`, `temperature`, `tool_choice`, `tools`, `top_p`

---

### Google: Gemini 2.5 Flash Image (Nano Banana)

**Model ID:** `google/gemini-2.5-flash-image`

**Description:**
Gemini 2.5 Flash Image, a.k.a. "Nano Banana," is a state-of-the-art image generation model with contextual understanding. Now generally available, it is capable of image generation, edits, and multi-turn conversations.

**Specifications:**
| Property | Value |
|----------|-------|
| Context Length | 32,768 tokens |
| Max Completion Tokens | 32,768 |
| Input Modalities | image, text |
| Output Modalities | image, text |

**Pricing:**
| Type | Cost |
|------|------|
| Prompt | $0.0003 / 1K tokens |
| Completion | $0.0025 / 1K tokens |
| Image Generation | $0.0012 / image |

**Best For:**
- Quick iterations and exploration
- Cost-effective prototyping
- Multi-turn image conversations
- Rapid image editing

**Supported Parameters:** `max_tokens`, `response_format`, `seed`, `structured_outputs`, `temperature`, `top_p`

---

## Vision Models (Image Input)

These models can **process images as input** but output text only. Useful for:
- OCR / Text extraction
- Image analysis
- Visual question answering
- Document processing

### Top Vision Models by Context Length

| Model ID | Name | Context | Max Completion |
|----------|------|---------|----------------|
| `x-ai/grok-4.1-fast` | xAI: Grok 4.1 Fast | 2,000,000 | 30,000 |
| `google/gemini-3-flash-preview` | Gemini 3 Flash Preview | 1,048,576 | 65,535 |
| `google/gemini-3-pro-preview` | Gemini 3 Pro Preview | 1,048,576 | 65,536 |
| `google/gemini-2.5-flash` | Gemini 2.5 Flash | 1,048,576 | 65,535 |
| `google/gemini-2.5-pro` | Gemini 2.5 Pro | 1,048,576 | 65,536 |
| `meta-llama/llama-4-maverick` | Llama 4 Maverick | 1,048,576 | 16,384 |
| `anthropic/claude-sonnet-4.5` | Claude Sonnet 4.5 | 1,000,000 | 64,000 |
| `anthropic/claude-sonnet-4` | Claude Sonnet 4 | 1,000,000 | 64,000 |
| `openai/gpt-5.2-pro` | GPT-5.2 Pro | 400,000 | 128,000 |
| `openai/gpt-5.1` | GPT-5.1 | 400,000 | 128,000 |
| `qwen/qwen3-vl-32b-instruct` | Qwen3 VL 32B Instruct | 131,072 | 32,768 |

*122 total vision models available*

---

## Model Comparison Tables

### Image Generation Cost Comparison (Sorted by Cost)

| Model | Prompt/1K | Completion/1K | Image Cost | Total Est. |
|-------|-----------|---------------|------------|------------|
| Gemini 2.5 Flash Image | $0.0003 | $0.0025 | $0.0012 | **Lowest** |
| GPT-5 Image Mini | $0.0025 | $0.0020 | N/A | Low |
| Gemini 3 Pro Image | $0.0020 | $0.0120 | $0.0670 | Medium |
| GPT-5 Image | $0.0100 | $0.0100 | N/A | **Highest** |

### Feature Comparison

| Feature | Gemini 2.5 Flash | Gemini 3 Pro | GPT-5 Image | GPT-5 Image Mini |
|---------|------------------|--------------|-------------|------------------|
| Max Context | 32K | 65K | 400K | 400K |
| Image Input | Yes | Yes | Yes | Yes |
| File Input | No | No | Yes | Yes |
| 4K Output | No | Yes | Unknown | Unknown |
| Text in Image | Good | Excellent | Excellent | Good |
| Speed | Fast | Medium | Medium | Fast |
| Cost | Very Low | Medium | High | Low |

---

## Recommendations

### By Use Case

| Use Case | Recommended Model | Reason |
|----------|-------------------|--------|
| Prototyping/Drafts | `gemini-2.5-flash-image` | Lowest cost, fast |
| Final Production | `gemini-3-pro-image-preview` | Best quality, 4K support |
| Text-Heavy Images | `gemini-3-pro-image-preview` | Superior text rendering |
| High Volume | `gpt-5-image-mini` | Best cost/quality ratio |
| Complex Edits | `gemini-3-pro-image-preview` | Fine-grained controls |
| PDF Extraction | `qwen/qwen3-vl-32b-instruct` | Excellent OCR |

### Cost Optimization Tips

1. **Draft Phase:** Use `gemini-2.5-flash-image` (~$0.001-0.003/image)
2. **Review Phase:** Use `gpt-5-image-mini` (~$0.003-0.005/image)
3. **Final Output:** Use `gemini-3-pro-image-preview` (~$0.008-0.015/image)
4. **Batch Processing:** Use `gpt-5-image-mini` for high volume

---

## Knowledge Base Status

All models in the knowledge base are verified available on OpenRouter:

### Image Generation Models (Verified)

| Model ID | YAML File | Status |
|----------|-----------|--------|
| `google/gemini-3-pro-image-preview` | `gemini-3-pro-image.yaml` | OK |
| `google/gemini-2.5-flash-image` | `gemini-2.5-flash-image.yaml` | OK |
| `openai/gpt-5-image` | `gpt-5-image.yaml` | OK |
| `openai/gpt-5-image-mini` | `gpt-5-image-mini.yaml` | OK |
| `black-forest-labs/flux.2-pro` | `flux-2-pro.yaml` | OK |
| `black-forest-labs/flux.2-max` | `flux-2-max.yaml` | OK |
| `riverflow/riverflow-v2-max` | `riverflow-v2-max.yaml` | OK |
| `bytedance-seed/seedream-4.5` | `seedream-4.5.yaml` | OK |
| `qwen/qwen3-vl-32b-instruct` | `qwen3-vl-32b-instruct.yaml` | OK (Vision/OCR) |

### Maintenance Recommendations

1. **Periodic Pricing Sync:** Verify pricing against OpenRouter API quarterly
2. **Model Capability Updates:** Check for new features/modalities when models are updated
3. **Add New Models:** Monitor OpenRouter for new image generation models

---

## API Usage Examples

### Text-to-Image Generation

```python
import requests

response = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    },
    json={
        "model": "google/gemini-2.5-flash-image",
        "messages": [
            {"role": "user", "content": "A serene mountain landscape at sunset"}
        ],
        "modalities": ["image", "text"]
    }
)
```

### Image-to-Image (Variation)

```python
import base64

with open("reference.png", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

response = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    },
    json={
        "model": "google/gemini-3-pro-image-preview",
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": "Create a variation with warmer colors"},
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_data}"}}
            ]
        }],
        "modalities": ["image", "text"]
    }
)
```

### With Aspect Ratio Control

```python
response = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    },
    json={
        "model": "google/gemini-2.5-flash-image",
        "messages": [
            {"role": "user", "content": "A cinematic landscape"}
        ],
        "modalities": ["image", "text"],
        "image_config": {
            "aspect_ratio": "16:9"
        }
    }
)
```

---

*Data retrieved from OpenRouter API on December 25, 2025*
*Run `curl https://openrouter.ai/api/v1/models` to get latest model list*
