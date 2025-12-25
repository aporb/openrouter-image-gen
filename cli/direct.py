"Direct execution CLI mode for scripting."

import sys
import json
import logging
import random
import base64
import mimetypes
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.client import OpenRouterClient
from src.knowledge import get_model_by_id
from src.pdf_utils import process_pdf_for_vision

# Configure console to use stderr for logs so stdout is clean for JSON
console = Console(stderr=True)
logger = logging.getLogger(__name__)


def direct_mode(
    model: str = typer.Option(..., "--model", "-m", help="Model ID to use"),
    prompt: str = typer.Option(..., "--prompt", "-p", help="Text prompt for image generation"),
    negative_prompt: str = typer.Option("", "--negative", "-n", help="Negative prompt"),
    aspect_ratio: str = typer.Option(None, "--aspect-ratio", "-a", help="Aspect ratio (e.g., 16:9, 1:1)"),
    image_size: str = typer.Option(None, "--image-size", "-s", help="Image size (1K, 2K, 4K)"),
    seed: int = typer.Option(None, "--seed", help="Random seed for reproducibility"),
    reference: Optional[Path] = typer.Option(None, "--reference", "-r", help="Reference image path for img2img"),
    count: int = typer.Option(1, "--count", "-c", help="Number of images to generate"),
    json_output: bool = typer.Option(False, "--json", help="Output result as JSON"),
):
    """Generate image directly from command line arguments.

    Example:
        openrouter-gen --model "google/gemini-2.5-flash-image" \
                     --prompt "a futuristic city" \
                     --aspect-ratio "16:9" \
                     --image-size "2K"
    """
    # Validate required parameters
    if not prompt:
        if json_output:
            print(json.dumps({"error": "--prompt is required"}))
            raise typer.Exit(1)
        console.print("[red]Error:[/red] --prompt is required")
        console.print("\n[yellow]Quick Fix:[/yellow]")
        console.print("Add: --prompt \"your image description\"")
        raise typer.Exit(1)

    # Initialize client
    try:
        client = OpenRouterClient()
    except Exception as e:
        if json_output:
            print(json.dumps({"error": f"Error initializing client: {e}"}))
            raise typer.Exit(1)
        console.print(f"[red]Error initializing client:[/red] {e}")
        console.print("\n[yellow]Setup Instructions:[/yellow]")
        console.print("1. Get your API key from https://openrouter.ai/keys")
        console.print("2. Create a .env file in the project directory")
        console.print("3. Add: OPENROUTER_API_KEY=your-key-here")
        console.print("\n[dim]Then run:[/dim] python cli/main.py generate --prompt \"your description\"")
        raise typer.Exit(1)

    # Process reference image
    ref_image_b64 = None
    if reference:
        if not reference.exists():
            if json_output:
                print(json.dumps({"error": f"Reference image not found: {reference}"}))
                raise typer.Exit(1)
            console.print(f"[red]Error:[/red] Reference image not found: {reference}")
            raise typer.Exit(1)
        
        try:
            mime_type, _ = mimetypes.guess_type(reference)
            if not mime_type:
                mime_type = "image/png"
            
            with open(reference, "rb") as f:
                raw_b64 = base64.b64encode(f.read()).decode("utf-8")
                ref_image_b64 = f"data:{mime_type};base64,{raw_b64}"
        except Exception as e:
            if json_output:
                print(json.dumps({"error": f"Failed to process reference image: {e}"}))
                raise typer.Exit(1)
            console.print(f"[red]Error processing reference image:[/red] {e}")
            raise typer.Exit(1)

    # Get model info for display
    if not json_output:
        model_info = get_model_by_id(model)
        if model_info:
            console.print(f"[cyan]Model:[/cyan] {model_info.name}")
            console.print(f"[dim]{model_info.description}[/dim]\n")
        else:
            console.print(f"[cyan]Model:[/cyan] {model}")

        # Display generation parameters
        console.print("[bold]Generation Parameters:[/bold]")
        console.print(f"  Prompt: {prompt}")
        if negative_prompt:
            console.print(f"  Negative: {negative_prompt}")
        if aspect_ratio:
            console.print(f"  Aspect Ratio: {aspect_ratio}")
        if image_size:
            console.print(f"  Image Size: {image_size}")
        if seed is not None:
            console.print(f"  Seed: {seed}")
        if reference:
            console.print(f"  Reference: {reference}")
        if count > 1:
            console.print(f"  Count: {count}")
        console.print()

    # Generate
    results = []
    
    for i in range(count):
        current_seed = seed
        if current_seed is None and count > 1:
            current_seed = random.randint(0, 4294967295)
        
        if not json_output:
            if count > 1:
                console.print(f"[cyan]Generating image {i+1}/{count}...[/cyan]")
            else:
                console.print("[bold cyan]Generating image...[/bold cyan]")
                console.print("[dim]This may take 30-60 seconds[/dim]\n")

        error_msg = None
        file_path = None
        cost = None

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True,
            disable=json_output
        ) as progress:
            task = progress.add_task("Generating...", total=None)
            
            file_path, error_msg, cost = client.generate_image(
                prompt=prompt,
                model=model,
                aspect_ratio=aspect_ratio,
                image_size=image_size,
                negative_prompt=negative_prompt if negative_prompt else None,
                seed=current_seed,
                reference_image=ref_image_b64,
            )

        if error_msg:
            if json_output:
                results.append({"error": error_msg, "seed": current_seed})
            else:
                console.print(f"[red]Error:[/red] {error_msg}")
            continue

        if json_output:
            results.append({
                "path": str(file_path),
                "cost": cost,
                "seed": current_seed
            })
        else:
            if cost:
                console.print(f"[yellow]Estimated cost: ${cost:.6f}[/yellow]")
            console.print(f"\n[green]✓ Image saved to:[/green] {file_path}")
            if count > 1:
                console.print("") # spacing

    if json_output:
        # Output strictly JSON to stdout
        output_data = results if count > 1 else (results[0] if results else {})
        print(json.dumps(output_data, indent=2))


def pdf_extract_mode(
    pdf_path: str = typer.Option(..., "--pdf", "-p", help="Path to the PDF file to process"),
    model: str = typer.Option("qwen/qwen3-vl-32b-instruct", "--model", "-m", help="Vision model ID to use"),
    output: str = typer.Option("output.md", "--output", "-o", help="Output markdown file path"),
    dpi: int = typer.Option(144, "--dpi", help="DPI for PDF to image conversion"),
    max_tokens: int = typer.Option(4000, "--max-tokens", help="Maximum tokens for each page extraction"),
    temperature: float = typer.Option(0.1, "--temperature", help="Response randomness (0-1)"),
):
    """Extract text from PDF using vision models and save to markdown file.

    Example:
        openrouter-gen --pdf-extract --pdf "document.pdf" \
                     --model "google/gemini-3-pro-preview" \
                     --output "output.md"
    """
    import os
    from pathlib import Path

    # Validate PDF file
    if not os.path.exists(pdf_path):
        console.print(f"[red]Error:[/red] PDF file does not exist: {pdf_path}")
        raise typer.Exit(1)

    # Initialize client
    try:
        client = OpenRouterClient()
    except Exception as e:
        console.print(f"[red]Error initializing client:[/red] {e}")
        console.print("\n[yellow]Setup Instructions:[/yellow]")
        console.print("1. Get your API key from https://openrouter.ai/keys")
        console.print("2. Create a .env file in the project directory")
        console.print("3. Add: OPENROUTER_API_KEY=your-key-here")
        raise typer.Exit(1)

    # Process PDF to images
    console.print(f"[cyan]Processing PDF:[/cyan] {pdf_path}")
    console.print("[bold cyan]Converting PDF pages to images...[/bold cyan]")

    try:
        pdf_pages = process_pdf_for_vision(pdf_path, dpi=dpi)
        console.print(f"[green]✓ Converted {len(pdf_pages)} pages[/green]\n")
    except Exception as e:
        console.print(f"[red]Error processing PDF:[/red] {e}")
        raise typer.Exit(1)

    # Extract text from each page
    extracted_content = []
    total_cost = 0.0

    # Progress bar for extraction
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=False,
    ) as progress:
        task = progress.add_task(f"Extracting text from {len(pdf_pages)} pages...", total=len(pdf_pages))

        for i, page_data in enumerate(pdf_pages):
            page_num = page_data["page_number"]
            image_base64 = page_data["image_base64"]

            # Update description
            progress.update(task, description=f"Extracting page {page_num}/{len(pdf_pages)}...")

            extracted_text, error, cost = client.extract_text_from_image(
                image_data=image_base64,
                prompt="Extract all text from this image. Return only the text content without any additional descriptions.",
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
            )

            if error:
                console.print(f"[red]Error extracting text from page {page_num}:[/red] {error}")
                extracted_text = f"[ERROR: Could not extract text from page {page_num}]"
            else:
                if cost:
                    total_cost += cost
                # console.print(f"[green]✓ Page {page_num} processed[/green]")
            
            progress.advance(task)

            extracted_content.append({
                "page_number": page_num,
                "content": extracted_text
            })

    # Write to markdown file
    console.print(f"\n[bold cyan]Writing extracted content to:[/bold cyan] {output}")

    try:
        with open(output, 'w', encoding='utf-8') as f:
            f.write(f"# Extracted Content from {os.path.basename(pdf_path)}\n\n")

            for page_data in extracted_content:
                page_num = page_data["page_number"]
                content = page_data["content"]

                f.write(f"## Page {page_num}\n\n")
                f.write(f"{content}\n\n")
                f.write("---\n\n")

        console.print(f"[green]✓ Content saved to:[/green] {output}")

        if total_cost > 0:
            console.print(f"[yellow]Estimated total cost: ${total_cost:.6f}[/yellow]")

    except Exception as e:
        console.print(f"[red]Error writing to file:[/red] {e}")
        raise typer.Exit(1)