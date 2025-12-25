"""Interactive CLI mode for guided image generation."""

import sys
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.client import OpenRouterClient
from src.knowledge import load_models, load_prompt_templates, get_model_by_id


console = Console()


def interactive_mode():
    """Run interactive menu mode."""
    console.print(Panel.fit(
        "[bold cyan]OpenRouter Image Generator[/bold cyan]\n"
        "[dim]Interactive Mode[/dim]",
        title="Welcome"
    ))

    # Initialize client
    try:
        client = OpenRouterClient()
    except Exception as e:
        console.print(f"[red]Error initializing client:[/red] {e}")
        console.print("\n[yellow]Setup Instructions:[/yellow]")
        console.print("1. Get your API key from https://openrouter.ai/keys")
        console.print("2. Create a .env file in the project directory")
        console.print("3. Add: OPENROUTER_API_KEY=your-key-here")
        console.print("\n[dim]Then run:[/dim] python cli/main.py interactive")
        raise typer.Exit(1)

    # Load resources
    models = load_models()
    templates = load_prompt_templates()

    if not models:
        console.print("[red]No models found in knowledge base![/red]")
        raise typer.Exit(1)

    # Model selection
    console.print("\n[bold]Select a Model:[/bold]")
    model_table = Table(title="Available Models")
    model_table.add_column("No.", style="cyan")
    model_table.add_column("Model", style="green")
    model_table.add_column("Best For", style="yellow")
    model_table.add_column("Cost", style="magenta")

    for idx, model in enumerate(models, 1):
        best_for = ", ".join(model.best_for[:3])
        if len(model.best_for) > 3:
            best_for += "..."
        model_table.add_row(str(idx), model.name, best_for, model.cost_estimate)

    console.print(model_table)

    model_choice = Prompt.ask(
        "[bold cyan]Enter model number[/bold cyan]",
        choices=[str(i) for i in range(1, len(models) + 1)],
    )
    selected_model = models[int(model_choice) - 1]

    console.print(f"\n[green]Selected:[/green] {selected_model.name}")
    console.print(f"[dim]{selected_model.description}[/dim]")

    # Prompt input
    prompt_options = list(templates.keys()) + ["Custom"]

    if templates:
        console.print("\n[bold]Prompt Templates:[/bold]")
        for idx, template_name in enumerate(prompt_options, 1):
            console.print(f"  {idx}. {template_name}")

        use_template = Prompt.ask(
            "[bold cyan]Use a template? (number or 'n')[/bold cyan]",
            default="n"
        )

        if use_template.lower() != "n":
            template_idx = int(use_template) - 1
            template_name = prompt_options[template_idx]

            if template_name == "Custom":
                prompt = Prompt.ask("[bold cyan]Enter your prompt[/bold cyan]")
            else:
                template_content = templates[template_name]
                console.print(f"\n[dim]Template: {template_name}[/dim]")
                console.print(f"[dim]{template_content[:200]}...[/dim]")
                prompt = Prompt.ask(
                    "[bold cyan]Enter prompt (or press Enter to use template)[/bold cyan]",
                    default=template_content
                )
        else:
            prompt = Prompt.ask("[bold cyan]Enter your prompt[/bold cyan]")
    else:
        prompt = Prompt.ask("[bold cyan]Enter your prompt[/bold cyan]")

    # Negative prompt
    negative_prompt = Prompt.ask(
        "[bold cyan]Negative prompt (optional, press Enter to skip)[/bold cyan]",
        default=""
    )

    # Aspect ratio (only for supported models)
    aspect_ratio = None
    if "image" in selected_model.output_modalities:
        console.print("\n[bold]Aspect Ratios:[/bold]")
        console.print("  1:1 (1024x1024)")
        console.print("  16:9 (1344x768)")
        console.print("  9:16 (768x1344)")
        console.print("  4:3 (1184x864)")
        console.print("  3:2 (1248x832)")
        console.print("  21:9 (1536x672)")

        use_ar = Prompt.ask(
            "[bold cyan]Customize aspect ratio? (y/n)[/bold cyan]",
            default="n"
        )
        if use_ar.lower() == "y":
            ar_choice = Prompt.ask(
                "[bold cyan]Enter aspect ratio (e.g., 16:9)[/bold cyan]",
                default="1:1"
            )
            aspect_ratio = ar_choice

    # Image size (only for Gemini models)
    image_size = None
    if "gemini" in selected_model.model_id.lower():
        console.print("\n[bold]Image Size (Gemini only):[/bold]")
        console.print("  1K (standard)")
        console.print("  2K (higher)")
        console.print("  4K (highest)")

        use_size = Prompt.ask(
            "[bold cyan]Customize image size? (y/n)[/bold cyan]",
            default="n"
        )
        if use_size.lower() == "y":
            size_choice = Prompt.ask(
                "[bold cyan]Enter size (1K, 2K, 4K)[/bold cyan]",
                default="1K"
            )
            image_size = size_choice

    # Seed (optional)
    seed = None
    use_seed = Prompt.ask(
        "[bold cyan]Set random seed for reproducibility? (y/n)[/bold cyan]",
        default="n"
    )
    if use_seed.lower() == "y":
        seed = int(Prompt.ask("[bold cyan]Enter seed number[/bold cyan]"))

    # Generate
    console.print("\n[bold cyan]Generating image...[/bold cyan]")
    console.print("[dim]This may take 30-60 seconds[/dim]\n")

    file_path, error, cost = client.generate_image(
        prompt=prompt,
        model=selected_model.model_id,
        aspect_ratio=aspect_ratio,
        image_size=image_size,
        negative_prompt=negative_prompt if negative_prompt else None,
        seed=seed,
    )

    if error:
        console.print(f"[red]Error: {error}[/red]")
        raise typer.Exit(1)

    if cost:
        console.print(f"[yellow]Estimated cost: ${cost:.6f}[/yellow]")

    console.print(f"\n[green]✓ Image saved to:[/green] {file_path}")
