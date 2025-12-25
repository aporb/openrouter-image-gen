from typer.testing import CliRunner
from cli.main import app

runner = CliRunner()

def test_version_command():
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.stdout

def test_models_command():
    result = runner.invoke(app, ["models"])
    assert result.exit_code == 0
    assert "Available Image Generation Models" in result.stdout

def test_prompts_command():
    result = runner.invoke(app, ["prompts"])
    assert result.exit_code == 0
    assert "Available Prompt Templates" in result.stdout

def test_generate_missing_args():
    result = runner.invoke(app, ["generate"])
    assert result.exit_code != 0
    # Use result.output to catch both stdout and stderr
    assert "Missing option" in result.output or "Error" in result.output

def test_generate_help():
    result = runner.invoke(app, ["generate", "--help"])
    assert result.exit_code == 0
    assert "--model" in result.stdout
    assert "--prompt" in result.stdout
