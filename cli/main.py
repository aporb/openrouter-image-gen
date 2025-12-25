"""CLI entry point using Typer."""

import sys
import logging
from typing import Optional
from pathlib import Path

import typer
from rich.console import Console

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from cli.interactive import interactive_mode
from cli.direct import direct_mode, pdf_extract_mode


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stderr)]
)
logger = logging.getLogger(__name__)


app = typer.Typer(
    name="openrouter-gen",
    help="OpenRouter Image Generation Pipeline",
    add_completion=False,
)


@app.command()
def interactive():
    """Launch interactive menu mode."""
    interactive_mode()


@app.command()
def generate(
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
    """Generate image directly with command-line arguments."""
    direct_mode(
        model=model,
        prompt=prompt,
        negative_prompt=negative_prompt,
        aspect_ratio=aspect_ratio,
        image_size=image_size,
        seed=seed,
        reference=reference,
        count=count,
        json_output=json_output,
    )


@app.command()
def pdf_extract(
    pdf_path: str = typer.Option(..., "--pdf", "-p", help="Path to the PDF file to process"),
    model: str = typer.Option("qwen/qwen3-vl-32b-instruct", "--model", "-m", help="Vision model ID to use"),
    output: str = typer.Option("output.md", "--output", "-o", help="Output markdown file path"),
    dpi: int = typer.Option(144, "--dpi", help="DPI for PDF to image conversion"),
    max_tokens: int = typer.Option(4000, "--max-tokens", help="Maximum tokens for each page extraction"),
    temperature: float = typer.Option(0.1, "--temperature", help="Response randomness (0-1)"),
):
    """Extract text from PDF using vision models and save to markdown file."""
    pdf_extract_mode(
        pdf_path=pdf_path,
        model=model,
        output=output,
        dpi=dpi,
        max_tokens=max_tokens,
        temperature=temperature,
    )


@app.command()
def models():
    """List available models from knowledge base with descriptions."""
    from src.knowledge import load_models

    console = Console()
    models = load_models()

    if not models:
        console.print("[red]No models found in knowledge base![/red]")
        raise typer.Exit(1)

    console.print("\n[bold cyan]Available Image Generation Models:[/bold cyan]")
    for model in models:
        console.print(f"  [green]{model.name}[/green] ({model.model_id})")
        console.print(f"    [dim]Best For:[/dim] {', '.join(model.best_for[:3])}")
        if len(model.best_for) > 3:
            console.print(f"    [dim]  [dim]and more...[/dim]")
        console.print(f"    [dim]Cost:[/dim] {model.cost_estimate}")

    console.print(f"\n[dim]💡 Tip:[/dim] {model.prompt_tips[0] if model.prompt_tips else 'N/A'}")
    console.print("\n[dim]Use: [cyan]openrouter-gen generate --model \"{model.model_id}\" --prompt \"<your prompt>\"[/cyan]")

    from rich.table import Table
    table = Table(title="Available Image Generation Models")
    table.add_column("Model ID", style="cyan")
    table.add_column("Name", style="green")
    table.add_column("Best For", style="yellow")
    table.add_column("Cost", style="magenta")

    for model in models:
        best_for = ", ".join(model.best_for)
        table.add_row(model.model_id, model.name, best_for, model.cost_estimate)

    console.print(table)


@app.command()
def prompts():
    """List available prompt templates with descriptions."""
    from src.knowledge import load_prompt_templates

    console = Console()
    templates = load_prompt_templates()

    if not templates:
        console.print("[red]No prompt templates found![/red]")
        raise typer.Exit(1)

    console.print("\n[bold cyan]📚 Available Prompt Templates:[/bold cyan]")

    descriptions = {
        "cinematic": "Movie-quality, dramatic imagery with cinematic lighting",
        "anime": "Anime, manga, Japanese-inspired artwork style",
        "logo-design": "Professional logo and brand mark designs",
        "photorealistic": "Hyper-realistic, photograph-like images",
        "digital-art": "Creative digital artwork and illustrations",
    }

    for name, content in templates.items():
        desc = descriptions.get(name, "")
        console.print(f"\n  [green]{name.upper()}[/green]")
        console.print(f"    [dim]{desc}[/dim]")
        # Show first 100 chars of template, escape any Rich markup
        preview = content[:100].replace("\n", " ").replace("[", r"\[")
        console.print(f"    [dim]Preview:[/dim] \"{preview}...\"")

    console.print("\n[dim]💡 Tip:[/dim] Load templates in interactive mode or use as inspiration!")
    console.print("[dim]Use: [cyan]openrouter-gen interactive[/cyan] to browse templates visually")


@app.command()
def examples():
    """Show example commands for common use cases."""
    console = Console()

    console.print("\n[bold cyan]🚀 Example Commands:[/bold cyan]\n")

    examples = [
        ("Quick Start", "Generate a basic image with defaults",
         "python cli/main.py generate --model \"google/gemini-2.5-flash-image\" --prompt \"A sunset over mountains\""),
        ("Specific Ratio", "Generate with specific aspect ratio",
         "python cli/main.py generate --model \"google/gemini-2.5-flash-image\" --prompt \"A portrait photo\" --aspect-ratio \"1:1\""),
        ("High Quality", "Generate with 4K quality (Gemini only)",
         "python cli/main.py generate --model \"google/gemini-3-pro-image-preview\" --prompt \"Detailed cityscape\" --image-size \"4K\" --aspect-ratio \"16:9\""),
        ("With Negative Prompt", "Avoid certain elements",
         "python cli/main.py generate --model \"black-forest-labs/flux.2-pro\" --prompt \"A beautiful flower\" --negative \"blurry, watermark\""),
        ("Reproducible", "Use seed for consistent results",
         "python cli/main.py generate --model \"google/gemini-2.5-flash-image\" --prompt \"Game character\" --seed 12345"),
        ("JSON Output", "Output result as JSON for scripts",
         "python cli/main.py generate --prompt \"Test\" --json"),
        ("Batch Generation", "Generate multiple variations",
         "python cli/main.py generate --prompt \"Test\" --count 2"),
    ]

    for title, desc, cmd in examples:
        console.print(f"[yellow]{title}[/yellow]: {desc}")
        console.print(f"  [dim]{cmd}[/dim]\n")

    console.print("[dim]💡 For more options: [cyan]openrouter-gen --help[/cyan]")


@app.command()
def version():
    """Show version information."""
    console = Console()
    console.print("[cyan]OpenRouter Image Generator[/cyan] [dim]v0.1.0[/dim]")


if __name__ == "__main__":
    app()