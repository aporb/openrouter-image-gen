"""Streamlit web UI for OpenRouter image generation."""

import sys
import json
import os
from pathlib import Path
from typing import Optional

import streamlit as st

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.client import OpenRouterClient
from src.knowledge import load_models, load_prompt_templates, get_model_by_id


# Persistent storage paths
DATA_DIR = project_root / "web" / "data"
DATA_DIR.mkdir(exist_ok=True)
PROMPT_HISTORY_FILE = DATA_DIR / "prompt_history.json"
SAVED_PROMPTS_FILE = DATA_DIR / "saved_prompts.json"
GALLERY_INDEX_FILE = DATA_DIR / "gallery_index.json"


def load_persistent_data():
    """Load persisted data from local JSON files."""
    # Load prompt history
    if PROMPT_HISTORY_FILE.exists():
        try:
            with open(PROMPT_HISTORY_FILE, "r") as f:
                st.session_state.prompt_history = json.load(f)
        except (json.JSONDecodeError, IOError):
            st.session_state.prompt_history = []
    else:
        st.session_state.prompt_history = []

    # Load saved prompts
    if SAVED_PROMPTS_FILE.exists():
        try:
            with open(SAVED_PROMPTS_FILE, "r") as f:
                st.session_state.saved_prompts = json.load(f)
        except (json.JSONDecodeError, IOError):
            st.session_state.saved_prompts = {}
    else:
        st.session_state.saved_prompts = {}

    # Load gallery index
    if GALLERY_INDEX_FILE.exists():
        try:
            with open(GALLERY_INDEX_FILE, "r") as f:
                gallery_data = json.load(f)
                # Convert relative paths to absolute
                for item in gallery_data:
                    if not os.path.isabs(item.get("path", "")):
                        item["path"] = str(project_root / item["path"])
                st.session_state.generated_images = gallery_data
        except (json.JSONDecodeError, IOError):
            st.session_state.generated_images = []
    else:
        st.session_state.generated_images = []


def save_persistent_data():
    """Save data to local JSON files."""
    # Save prompt history (max 50 items)
    history_to_save = st.session_state.prompt_history[:50]
    with open(PROMPT_HISTORY_FILE, "w") as f:
        json.dump(history_to_save, f)

    # Save saved prompts
    with open(SAVED_PROMPTS_FILE, "w") as f:
        json.dump(st.session_state.saved_prompts, f)

    # Save gallery index with relative paths
    gallery_to_save = []
    for item in st.session_state.generated_images:
        item_copy = item.copy()
        # Convert absolute paths to relative
        if item_copy["path"].startswith(str(project_root)):
            item_copy["path"] = os.path.relpath(item_copy["path"], project_root)
        gallery_to_save.append(item_copy)

    with open(GALLERY_INDEX_FILE, "w") as f:
        json.dump(gallery_to_save, f, indent=2)


def init_session_state():
    """Initialize session state variables."""
    if "generated_images" not in st.session_state:
        st.session_state.generated_images = []
    if "last_prompt" not in st.session_state:
        st.session_state.last_prompt = ""
    if "onboarding_complete" not in st.session_state:
        st.session_state.onboarding_complete = False
    if "total_cost" not in st.session_state:
        st.session_state.total_cost = 0.0
    if "api_key" not in st.session_state:
        st.session_state.api_key = ""
    if "prompt_history" not in st.session_state:
        st.session_state.prompt_history = []
    if "saved_prompts" not in st.session_state:
        st.session_state.saved_prompts = {}  # {name: prompt_content}
    if "style_presets" not in st.session_state:
        st.session_state.style_presets = {
            "Cinematic Portrait": {
                "aspect_ratio": "2:3",
                "negative_prompt": "blurry, low quality, distortion, deformed",
                "prompt_suffix": "cinematic lighting, dramatic shadows, professional photography, 8K"
            },
            "Anime Art": {
                "aspect_ratio": "16:9",
                "negative_prompt": "photorealistic, realistic, 3d render",
                "prompt_suffix": "anime style, cel shading, vibrant colors, clean lines, manga aesthetic"
            },
            "Minimal Logo": {
                "aspect_ratio": "1:1",
                "negative_prompt": "complex, detailed, textured, gradient",
                "prompt_suffix": "minimalist logo, vector art, clean lines, flat design, professional branding"
            },
            "Digital Art": {
                "aspect_ratio": "16:9",
                "negative_prompt": "photorealistic, photo, realistic",
                "prompt_suffix": "digital art, concept art, highly detailed, artistic composition"
            },
            "Product Shot": {
                "aspect_ratio": "4:3",
                "negative_prompt": "people, text, watermarks, distortion",
                "prompt_suffix": "product photography, studio lighting, clean background, commercial quality"
            },
        }


def render_sidebar():
    """Render sidebar with model selection and parameters."""
    st.sidebar.title("⚙️ Configuration")

    # API Key section
    from src.config import settings
    env_api_key = settings.openrouter_api_key or ""

    if env_api_key:
        st.sidebar.success("✅ API Key loaded from .env")
    else:
        st.sidebar.info("🔑 Enter your API key below")

    user_api_key = st.sidebar.text_input(
        "OpenRouter API Key",
        type="password",
        value=st.session_state.api_key,
        placeholder="sk-or-...",
        help="Enter your OpenRouter API key (optional if set in .env)"
    )

    # Update session state if user changed the key
    if user_api_key != st.session_state.api_key:
        st.session_state.api_key = user_api_key

    # Determine which API key to use
    active_api_key = user_api_key if user_api_key else env_api_key

    if not active_api_key:
        st.sidebar.warning("⚠️ No API key set. You need an API key to generate images.")

    # Load resources
    models = load_models()
    templates = load_prompt_templates()

    if not models:
        st.sidebar.error("⚠️ No models found. Check knowledge/models/ directory.")
        return None

    # Model selection
    st.sidebar.subheader("Model Selection")

    # Display aspect ratio help
    with st.sidebar.expander("💡 Aspect Ratio Guide", expanded=False):
        st.markdown("""
| Ratio | Dimensions | Best For |
|--------|-----------|----------|
| 1:1 | 1024×1024 | Portraits, squares |
| 16:9 | 1344×768 | Cinematic, wallpapers |
| 9:16 | 768×1344 | Mobile, stories |
| 4:3 | 1184×864 | Standard photos |
| 3:2 | 1248×832 | Landscapes |
""")

    model_options = {f"{m.name} ({m.cost_estimate})": m for m in models}
    selected_model_display = st.sidebar.selectbox(
        "Select Model",
        options=list(model_options.keys()),
        help="Choose an image generation model"
    )
    selected_model = model_options[selected_model_display]
    selected_model_id = selected_model.model_id

    # Check model capabilities
    supports_image_input = "image" in getattr(selected_model, "input_modalities", ["text"])
    supports_image_output = "image" in getattr(selected_model, "output_modalities", ["image"])

    # Show model info
    with st.sidebar.expander("📋 Model Details", expanded=False):
        st.markdown(f"**Description:** {getattr(selected_model, 'description', 'N/A')}")
        st.markdown(f"**Best For:** {', '.join(getattr(selected_model, 'best_for', []))}")
        st.markdown(f"**Cost:** {getattr(selected_model, 'cost_estimate', 'N/A')}")
        if getattr(selected_model, 'prompt_tips', None):
            st.markdown("**Prompt Tips:**")
            for tip in selected_model.prompt_tips:
                st.markdown(f"- {tip}")

    # Estimated Cost Calculator
    st.sidebar.subheader("💰 Estimated Cost")
    cost_str = getattr(selected_model, 'cost_estimate', '$0.01').replace("$", "").replace("per image", "").strip()
    try:
        if "-" in cost_str:
            low, high = map(float, cost_str.split("-"))
            avg_cost = (low + high) / 2
        else:
            avg_cost = float(cost_str)
        st.sidebar.metric("Per Image", f"~${avg_cost:.4f}")
        st.sidebar.caption(f"Range: {selected_model.cost_estimate}")
    except:
        st.sidebar.caption("Cost varies by usage")

    # Batch Generation option
    st.sidebar.subheader("📦 Batch Generation")
    batch_mode = st.sidebar.checkbox("Generate multiple variations", value=False, help="Generate 2-4 variations of the same prompt")
    num_variations = 2
    if batch_mode:
        num_variations = st.sidebar.slider("Number of variations", min_value=2, max_value=4, value=2, help="How many images to generate")
        st.sidebar.caption(f"Total estimated cost: ~${avg_cost * num_variations:.4f}" if 'avg_cost' in dir() else "Cost varies")

    # Prompt History
    st.sidebar.subheader("📜 Prompt History")
    if st.session_state.prompt_history:
        history_options = ["Select from history..."] + list(st.session_state.prompt_history)
        selected_history = st.sidebar.selectbox(
            "Recent prompts",
            options=history_options,
            key="history_selector",
            help="Click to reuse a previous prompt"
        )
        if selected_history != "Select from history...":
            st.session_state.last_prompt = selected_history
        if st.sidebar.button("🗑️ Clear History", use_container_width=True):
            st.session_state.prompt_history = []
            save_persistent_data()  # Persist history cleared
            st.rerun()
    else:
        st.sidebar.caption("No prompt history yet")

    # Saved Prompts
    st.sidebar.subheader("⭐ Saved Prompts")
    if st.session_state.saved_prompts:
        saved_options = ["Select saved prompt..."] + list(st.session_state.saved_prompts.keys())
        selected_saved = st.sidebar.selectbox(
            "Saved favorites",
            options=saved_options,
            key="saved_selector",
            help="Your saved favorite prompts"
        )
        if selected_saved != "Select saved prompt...":
            st.session_state.last_prompt = st.session_state.saved_prompts[selected_saved]
        # Delete option
        delete_prompt = st.sidebar.selectbox(
            "🗑️ Delete saved",
            options=["(select to delete)"] + list(st.session_state.saved_prompts.keys()),
            key="delete_saved_selector"
        )
        if delete_prompt != "(select to delete)":
            del st.session_state.saved_prompts[delete_prompt]
            save_persistent_data()  # Persist changes
            st.rerun()
    else:
        st.sidebar.caption("No saved prompts yet")

    # Save current prompt
    col_save1, col_save2 = st.sidebar.columns([2, 1])
    with col_save1:
        save_name = st.text_input("Save as", placeholder="My awesome prompt", key="save_name_input")
    with col_save2:
        save_btn = st.button("💾", key="save_prompt_btn", help="Save current prompt")
    if save_btn and save_name and st.session_state.last_prompt:
        st.session_state.saved_prompts[save_name] = st.session_state.last_prompt
        save_persistent_data()  # Persist changes
        st.success(f"Saved '{save_name}'!")
        st.rerun()

    # Style Presets
    st.sidebar.subheader("🎨 Style Presets")
    preset_options = ["None"] + list(st.session_state.style_presets.keys())
    selected_preset = st.sidebar.selectbox(
        "Apply preset",
        options=preset_options,
        key="preset_selector",
        help="Apply a pre-configured style"
    )
    preset_negative_prompt = ""
    preset_aspect_ratio = None
    if selected_preset != "None":
        preset = st.session_state.style_presets[selected_preset]
        preset_negative_prompt = preset.get("negative_prompt", "")
        preset_aspect_ratio = preset.get("aspect_ratio")

    # Prompt input
    st.sidebar.subheader("Prompt")

    # Template selection
    if templates:
        template_options = ["Custom"] + list(templates.keys())
        selected_template = st.sidebar.selectbox(
            "Load Template",
            options=template_options,
            help="Load a pre-made prompt template"
        )

        if selected_template != "Custom":
            template_content = templates[selected_template]
            st.sidebar.text_area(
                "Template Content",
                value=template_content,
                height=150,
                disabled=True,
                help="Read-only template preview"
            )

    # Combine base prompt with preset suffix if applicable
    base_prompt = st.session_state.last_prompt
    if selected_preset != "None":
        preset_suffix = st.session_state.style_presets[selected_preset].get("prompt_suffix", "")
        if preset_suffix:
            base_prompt = f"{base_prompt}, {preset_suffix}" if base_prompt else preset_suffix

    prompt = st.sidebar.text_area(
        "Your Prompt",
        height=150,
        help="Describe the image you want to generate",
        value=base_prompt
    )

    # Negative prompt (with preset)
    combined_negative = preset_negative_prompt
    if st.session_state.get("last_negative_prompt"):
        combined_negative = f"{preset_negative_prompt}, {st.session_state.last_negative_prompt}" if preset_negative_prompt else st.session_state.last_negative_prompt

    negative_prompt = st.sidebar.text_area(
        "Negative Prompt (Optional)",
        height=80,
        help="What to avoid in the generated image",
        value=combined_negative
    )

    # Advanced parameters
    st.sidebar.subheader("Advanced")

    # Aspect ratio (with preset default)
    aspect_ratios = ["1:1", "16:9", "9:16", "4:3", "3:2", "21:9", "2:3", "3:4", "4:5", "5:4"]
    default_ar_index = 0
    if preset_aspect_ratio and preset_aspect_ratio in aspect_ratios:
        default_ar_index = aspect_ratios.index(preset_aspect_ratio)
    aspect_ratio = st.sidebar.selectbox(
        "Aspect Ratio",
        options=aspect_ratios,
        index=default_ar_index,
        help="Image aspect ratio"
    )

    # Image size (only for Gemini models)
    image_size = None
    if "gemini" in selected_model_id.lower():
        image_sizes = ["1K", "2K", "4K"]
        image_size = st.sidebar.selectbox(
            "Image Size (Gemini only)",
            options=image_sizes,
            index=0,
            help="Resolution quality (1K=standard, 2K=higher, 4K=highest)"
        )

    # Seed
    use_seed = st.sidebar.checkbox("Set Random Seed", help="Use same seed for reproducible results")
    seed = None
    if use_seed:
        seed = st.sidebar.number_input(
            "Seed Value",
            min_value=0,
            max_value=9999999999,
            value=42,
            help="Set for reproducible results"
        )

    # Image-to-Image / Variation mode
    st.sidebar.subheader("🖼️ Image-to-Image")
    img2img_mode = st.sidebar.checkbox(
        "Use reference image",
        value=False,
        help="Generate variations based on an uploaded image"
    )
    reference_image = None
    reference_image_data = None
    if img2img_mode:
        if not supports_image_input:
            st.sidebar.warning(f"⚠️ Model may not fully support image input")
        st.sidebar.info("📁 Upload a reference image")
        uploaded_file = st.sidebar.file_uploader(
            "Reference image",
            type=['png', 'jpg', 'jpeg', 'webp'],
            help="Upload an image to generate variations of",
            key="ref_image_uploader"
        )
        if uploaded_file:
            import base64
            # Read and encode image
            image_bytes = uploaded_file.read()
            # Convert to base64 data URL
            mime_type = uploaded_file.type or "image/png"
            ext = mime_type.split('/')[-1] if '/' in mime_type else 'png'
            reference_image_data = f"data:{mime_type};base64,{base64.b64encode(image_bytes).decode()}"
            reference_image = reference_image_data
            st.sidebar.image(uploaded_file, caption="Reference", use_container_width=True)

            # Strength/similarity slider
            img2img_strength = st.sidebar.slider(
                "Variation strength",
                min_value=0.1,
                max_value=1.0,
                value=0.5,
                step=0.1,
                help="Lower = closer to reference, Higher = more creative freedom"
            )
            if img2img_strength < 0.3:
                st.sidebar.caption("🔒 Strong similarity (low creativity)")
            elif img2img_strength > 0.7:
                st.sidebar.caption("🎨 Creative freedom (loose interpretation)")
            else:
                st.sidebar.caption("⚖️ Balanced approach")
        else:
            st.sidebar.warning("Please upload a reference image")

    # Cost tracking display
    st.sidebar.subheader("💰 Cost Tracking")
    if st.session_state.total_cost > 0:
        st.metric(label="Total Spent", value=f"${st.session_state.total_cost:.4f}")
    else:
        st.info("No costs tracked yet")

    return (selected_model_id, prompt, negative_prompt, aspect_ratio, image_size, seed,
            active_api_key, batch_mode, num_variations, img2img_mode, reference_image, reference_image_data)


def render_result_card(file_path, prompt, model_name, cost, aspect_ratio, image_size, seed, timestamp, image_metadata=None):
    """Render a beautiful result card for newly generated image."""
    st.markdown("---")
    st.markdown("### ✨ Your Generated Image")

    # Main card container
    with st.container():
        # Image
        st.image(str(file_path), use_container_width=True)

        # Image metadata
        if image_metadata:
            col_meta1, col_meta2, col_meta3 = st.columns(3)
            with col_meta1:
                st.caption(f"📐 {image_metadata['dimensions']}")
            with col_meta2:
                st.caption(f"📁 {image_metadata['format'].upper()} | {image_metadata['size_formatted']}")
            with col_meta3:
                st.caption(f"🎨 {image_metadata.get('color_mode', 'RGB')}")

        # Metadata grid
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("🤖 Model", model_name)

        with col2:
            ratio_text = aspect_ratio or "1:1"
            size_text = f"{ratio_text}" + (f" ({image_size})" if image_size else "")
            st.metric("📐 Size", size_text)

        with col3:
            cost_value = f"${cost:.6f}" if cost else "$0.000000"
            st.metric("💰 Cost", cost_value)

        with col4:
            st.metric("⏱️ Time", timestamp.split()[1][:5])

        # Additional details in expander
        with st.expander("📋 Generation Details", expanded=False):
            st.markdown(f"**Prompt:** {prompt}")

            if seed is not None:
                st.markdown(f"**Seed:** `{seed}`")
                st.info("💡 Use the same seed with the same prompt to reproduce this result")

            if aspect_ratio:
                st.markdown(f"**Aspect Ratio:** {aspect_ratio}")

            if image_size:
                st.markdown(f"**Resolution:** {image_size}")

            if image_metadata:
                st.markdown(f"**Dimensions:** {image_metadata['dimensions']}")
                st.markdown(f"**File Size:** {image_metadata['size_formatted']}")
                st.markdown(f"**Format:** {image_metadata['format'].upper()}")

        # Download button
        col_left, col_center, col_right = st.columns([1, 2, 1])
        with col_center:
            with open(file_path, "rb") as f:
                st.download_button(
                    label="⬇️ Download Image",
                    data=f.read(),
                    file_name=file_path.name,
                    mime=f"image/{file_path.suffix[1:]}",
                    use_container_width=True
                )


def render_gallery():
    """Render gallery of generated images."""
    if not st.session_state.generated_images:
        st.info("🖼️ No images generated yet. Use the sidebar to create your first image!")
        return

    st.subheader("📸 Generated Images Gallery")

    # Display images in reverse chronological order
    for idx, img_data in enumerate(reversed(st.session_state.generated_images)):
        with st.container():
            # Card header with timestamp and batch indicator
            col_left, col_right = st.columns([4, 1])
            with col_left:
                if img_data.get('batch_mode') and img_data.get('batch_index'):
                    st.markdown(f"**Generated at:** {img_data['timestamp']} · **Variation {img_data['batch_index']}**")
                else:
                    st.markdown(f"**Generated at:** {img_data['timestamp']}")
            with col_right:
                st.markdown(f"*{idx + 1} of {len(st.session_state.generated_images)}*")

            # Image and info
            col1, col2 = st.columns([2, 1])

            with col1:
                st.image(img_data["path"], use_container_width=True)

                # Image metadata display
                if img_data.get("metadata"):
                    md = img_data["metadata"]
                    col_meta1, col_meta2, col_meta3 = st.columns(3)
                    col_meta1.caption(f"📐 {md.get('dimensions', 'N/A')}")
                    col_meta2.caption(f"📁 {md.get('format', 'Unknown').upper()} | {md.get('size_formatted', 'N/A')}")
                    col_meta3.caption(f"🎨 {md.get('color_mode', 'RGB')}")

            with col2:
                # Model name
                model_name = img_data.get("model_name", img_data["model"])
                st.markdown(f"**🤖 Model:** {model_name}")

                # Cost
                if img_data.get("cost"):
                    st.markdown(f"**💰 Cost:** ${img_data['cost']:.6f}")

                # Size info
                size_info = []
                if img_data.get("aspect_ratio"):
                    size_info.append(img_data["aspect_ratio"])
                if img_data.get("image_size"):
                    size_info.append(img_data["image_size"])
                if size_info:
                    st.markdown(f"**📐 Size:** {' · '.join(size_info)}")

                # Seed
                if img_data.get("seed") is not None:
                    st.markdown(f"**🎲 Seed:** `{img_data['seed']}`")

                # Download button
                st.markdown("---")
                with open(img_data["path"], "rb") as f:
                    st.download_button(
                        label="⬇️ Download",
                        data=f.read(),
                        file_name=img_data["filename"],
                        mime=f"image/{img_data['format']}",
                        key=f"download_{img_data['filename']}",
                        use_container_width=True
                    )

            # Prompt in expander
            with st.expander(f"💬 View Prompt", expanded=False):
                st.markdown(img_data["prompt"])

            # Divider
            st.markdown("---")


def show_onboarding():
    """Show onboarding modal for first-time users."""
    if "onboarding_complete" not in st.session_state:
        st.session_state.onboarding_complete = True
        return

    with st.expander("👋 Getting Started - First Time Setup", expanded=True):
        st.markdown("### Welcome to OpenRouter Image Generator!")

        st.markdown("**This tool helps you generate AI images using the OpenRouter API.**")

        col1, col2 = st.columns([1, 2])
        with col1:
            st.markdown("""
**Features:**
- 🎨 Generate images with 8+ state-of-the-art models
- 💻 Choose between Web UI or CLI
- 📚 Access curated prompt templates
- ⚙️ Control aspect ratio, size, and more
""")

        with col2:
            st.info("""
**Quick Setup:**
1. Get your API key from [openrouter.ai/keys](https://openrouter.ai/keys)
2. **Option A:** Add to `.env` file (see instructions below)
3. **Option B:** Enter directly in the sidebar API key field
4. Click "I've Set Up My API Key" below
""")

        st.markdown("---")

        with st.expander("📖 How to Get Your API Key", expanded=False):
            st.markdown("""
1. Visit [OpenRouter Keys](https://openrouter.ai/keys)
2. Sign in or create an account
3. Click "Create new key"
4. Copy your key (starts with `sk-or-`)

**Option A: Add to `.env` file**
```bash
OPENROUTER_API_KEY=sk-or-xxx...your-key-here
```

**Option B: Enter in UI**
- Enter your API key in the sidebar "OpenRouter API Key" field
- The key is only stored in your browser session
""")

        api_key_set = st.checkbox("✅ I've Set Up My API Key", key="onboarding_check")

        if api_key_set:
            st.success("Great! You can now start generating images.")
            st.session_state.onboarding_complete = True


def get_image_metadata(file_path):
    """Extract metadata from generated image."""
    from PIL import Image
    import os

    try:
        img = Image.open(file_path)
        width, height = img.size

        # Format file size
        file_size = os.path.getsize(file_path)
        if file_size < 1024:
            size_formatted = f"{file_size} B"
        elif file_size < 1024 * 1024:
            size_formatted = f"{file_size / 1024:.1f} KB"
        else:
            size_formatted = f"{file_size / (1024 * 1024):.1f} MB"

        return {
            "dimensions": f"{width} × {height} px",
            "format": img.format or "Unknown",
            "size_formatted": size_formatted,
            "color_mode": img.mode,
            "width": width,
            "height": height,
        }
    except Exception:
        return None


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="OpenRouter Image Generator",
        page_icon="🎨",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    init_session_state()
    load_persistent_data()  # Load saved data from disk
    show_onboarding()

    st.title("🎨 OpenRouter Image Generator")
    st.markdown("---")

    # Render sidebar
    (model_id, prompt, negative_prompt, aspect_ratio, image_size, seed,
     active_api_key, batch_mode, num_variations, img2img_mode, reference_image,
     reference_image_data) = render_sidebar()

    # Generate button
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        # Check if img2img mode is ready
        img2img_ready = True
        if img2img_mode and not reference_image_data:
            img2img_ready = False

        generate_clicked = st.button(
            "✨ Generate Image" + ("s" if batch_mode and num_variations > 1 else ""),
            type="primary",
            use_container_width=True,
            disabled=not prompt or not active_api_key or (img2img_mode and not img2img_ready)
        )

        if not active_api_key:
            st.warning("⚠️ Please enter your API key in the sidebar to generate images.")
        elif img2img_mode and not reference_image_data:
            st.warning("⚠️ Please upload a reference image for image-to-image mode")

    # Generation logic
    if generate_clicked and prompt and active_api_key:
        # Save to prompt history
        if prompt not in st.session_state.prompt_history:
            st.session_state.prompt_history.insert(0, prompt)
            if len(st.session_state.prompt_history) > 20:
                st.session_state.prompt_history = st.session_state.prompt_history[:20]
        save_persistent_data()  # Persist history

        # Create a progress container
        progress_container = st.container()

        with progress_container:
            st.markdown("### 🎨 Image Generation Progress")

            # Progress stages
            progress_bar = st.progress(0)
            status_placeholder = st.empty()

            # Stage 1: Initializing
            status_placeholder.info("🔧 Initializing AI model...")
            progress_bar.progress(10)

            import time
            time.sleep(0.3)

            try:
                client = OpenRouterClient(api_key=active_api_key)

                # Get model info for display
                model_info = get_model_by_id(model_id)
                model_name = model_info.name if model_info else model_id

                generated_count = 0
                total_cost = 0

                # Determine the reference image to use
                img_ref = reference_image_data if img2img_mode and reference_image_data else None

                # Generate multiple variations if batch mode
                for variation_idx in range(num_variations):
                    # Update seed for each variation if not explicitly set
                    current_seed = seed
                    if batch_mode and seed is None:
                        current_seed = variation_idx + 42  # Base seed + index

                    # Vary the seed for each batch item
                    if batch_mode and seed is not None:
                        current_seed = seed + variation_idx

                    # Progress update for this variation
                    if num_variations > 1:
                        st.markdown(f"**Generating variation {variation_idx + 1} of {num_variations}...**")

                    # Stage 2: Processing prompt
                    status_placeholder.info("💭 Processing your prompt...")
                    progress_bar.progress(30)

                    # Stage 3: Generating
                    if img2img_mode:
                        status_placeholder.info("🎨 Creating variation from your image... (this may take 30-60 seconds)")
                    else:
                        status_placeholder.info("🎨 Generating image... (this may take 30-60 seconds)")
                    progress_bar.progress(60)

                    file_path, error, cost = client.generate_image(
                        prompt=prompt,
                        model=model_id,
                        aspect_ratio=aspect_ratio,
                        image_size=image_size,
                        negative_prompt=negative_prompt if negative_prompt else None,
                        seed=current_seed,
                        reference_image=img_ref,
                    )

                    if error:
                        st.error(f"❌ Generation failed: {error}")
                        continue

                    generated_count += 1
                    total_cost += cost if cost else 0

                    # Get image metadata
                    image_metadata = get_image_metadata(file_path)

                    # Add to gallery
                    from datetime import datetime
                    generation_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    st.session_state.generated_images.append({
                        "path": str(file_path),
                        "filename": file_path.name,
                        "prompt": prompt,
                        "model": model_id,
                        "model_name": model_name,
                        "timestamp": generation_time,
                        "cost": cost,
                        "format": file_path.suffix[1:],
                        "aspect_ratio": aspect_ratio,
                        "image_size": image_size,
                        "seed": current_seed,
                        "metadata": image_metadata,
                        "batch_mode": batch_mode,
                        "batch_index": variation_idx + 1 if batch_mode else None,
                        "img2img_mode": img2img_mode,
                    })
                    save_persistent_data()  # Persist gallery data

                    # Display result card for each generated image
                    render_result_card(
                        file_path=str(file_path),
                        prompt=prompt,
                        model_name=model_name,
                        cost=cost,
                        aspect_ratio=aspect_ratio,
                        image_size=image_size,
                        seed=current_seed,
                        timestamp=generation_time,
                        image_metadata=image_metadata
                    )

                    st.markdown("---")

                # Update total cost
                st.session_state.total_cost += total_cost

                # Stage 4: Finalizing
                status_placeholder.info("✨ Finalizing...")
                progress_bar.progress(90)
                time.sleep(0.3)

                # Clear progress
                progress_bar.progress(100)
                status_placeholder.empty()
                progress_container.empty()

                # Success message
                if generated_count == 1:
                    st.success(f"✅ Image generated successfully! Cost: ${total_cost:.6f}")
                else:
                    st.success(f"✅ Generated {generated_count} images! Total cost: ${total_cost:.6f}")

            except Exception as e:
                progress_container.empty()
                st.error(f"❌ Error: {e}")
                st.info("💡 Make sure your OPENROUTER_API_KEY is set correctly in the .env file")

    # Render gallery
    st.markdown("---")
    render_gallery()

    # Batch download section
    if st.session_state.generated_images:
        st.markdown("### 📦 Batch Operations")

        col_batch1, col_batch2 = st.columns(2)

        with col_batch1:
            # Batch download as ZIP
            import io
            import zipfile

            if st.button("📥 Download All as ZIP", use_container_width=True):
                # Create ZIP in memory
                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                    for img_data in st.session_state.generated_images:
                        file_path = img_data["path"]
                        if os.path.exists(file_path):
                            zip_file.write(file_path, img_data["filename"])

                # Create metadata file
                metadata_content = "Generated Images Metadata\n"
                metadata_content += "=" * 50 + "\n\n"
                for img_data in st.session_state.generated_images:
                    metadata_content += f"File: {img_data['filename']}\n"
                    metadata_content += f"Model: {img_data.get('model_name', img_data['model'])}\n"
                    metadata_content += f"Timestamp: {img_data['timestamp']}\n"
                    metadata_content += f"Cost: ${img_data.get('cost', 0):.6f}\n"
                    if img_data.get('metadata'):
                        md = img_data['metadata']
                        metadata_content += f"Dimensions: {md.get('dimensions', 'N/A')}\n"
                    metadata_content += f"Prompt: {img_data['prompt'][:200]}...\n"
                    metadata_content += "-" * 50 + "\n\n"

                zip_buffer.seek(0)
                st.download_button(
                    label="📥 Click to Download ZIP",
                    data=zip_buffer.getvalue(),
                    file_name="generated_images.zip",
                    mime="application/zip",
                    use_container_width=True
                )

        with col_batch2:
            # Clear gallery
            if st.button("🗑️ Clear Gallery", type="secondary", use_container_width=True):
                st.session_state.generated_images = []
                st.session_state.total_cost = 0.0
                save_persistent_data()  # Persist gallery cleared
                st.rerun()

    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: gray;'>
            <small>Built with ❤️ using OpenRouter API | Powered by Streamlit</small>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
