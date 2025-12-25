# CLI Development Next Steps

**Created:** December 25, 2025
**Last Verified:** December 25, 2025
**Status:** ALL PHASES COMPLETE

---

## Quick Start Checklist

All blocking issues have been fixed:

- [x] Fix import path in `src/client.py:311` - **DONE**
- [x] Fix import path in `tests/test_client.py:41` - **DONE**
- [x] Fix Pydantic v2 syntax in `src/config.py:12-16` - **DONE**
- [x] Remove duplicate class in `src/models.py` - **DONE** (now 107 lines)
- [x] Add missing deps to `pyproject.toml` - **DONE**

---

## Phase 1: Critical Bug Fixes - COMPLETE

### 1.1 Fix Import Path in Client - DONE

**File:** `src/client.py:311`

```python
from src.knowledge import load_models  # Fixed
```

---

### 1.2 Fix Import Path in Tests - DONE

**File:** `tests/test_client.py:41`

```python
from src.utils import get_aspect_ratio_dimensions  # Fixed
```

---

### 1.3 Fix Pydantic v2 Configuration - DONE

**File:** `src/config.py:12-16`

```python
model_config = SettingsConfigDict(
    env_file=".env",
    env_file_encoding="utf-8",
    case_sensitive=False
)
```

---

### 1.4 Remove Duplicate Class Definition - DONE

**File:** `src/models.py`

Only one `ImageUrl` class definition exists (line 20-23). File is now 107 lines.

---

### 1.5 Add Missing Dependencies - DONE

**File:** `pyproject.toml:17-18`

```toml
"PyMuPDF>=1.23.0",
"pdf2image>=1.16.0",
```

---

## Phase 2: Error Handling Improvements - COMPLETE

### 2.1 Fix Bare Except Clauses - DONE

**File:** `src/client.py:174, 294`

All bare `except:` changed to `except Exception:`.

---

### 2.2 Add API Key Validation - DONE

**File:** `src/client.py:34-35`

```python
if not self.api_key:
    raise ValueError("API key required. Set OPENROUTER_API_KEY env var or pass api_key parameter.")
```

---

### 2.3 Add Input Validation - DONE

**File:** `src/client.py:69-72`

```python
if not prompt or not prompt.strip():
    return None, "Prompt cannot be empty", None
if not model or not model.strip():
    return None, "Model ID required", None
```

---

### 2.4 Use Timing Variables - DONE

Unused `start_time` variables were removed (Option A).

---

### 2.5 Add Rate Limit Handling - DONE

**File:** `src/client.py:114-126`

Retry logic with exponential backoff implemented:

```python
max_retries = 3
for attempt in range(max_retries):
    ...
    if response.status_code == 429:
        wait_time = 2 ** attempt
        time.sleep(wait_time)
        continue
```

---

## Phase 3: CLI Feature Improvements - COMPLETE

### 3.1 Add Image-to-Image CLI Support - DONE

**Files:** `cli/main.py:49`, `cli/direct.py:36`

```python
reference: Optional[Path] = typer.Option(None, "--reference", "-r", help="Reference image path for img2img"),
```

---

### 3.2 Add Batch Mode - DONE

**Files:** `cli/main.py:50`, `cli/direct.py:37`

```python
count: int = typer.Option(1, "--count", "-c", help="Number of images to generate"),
```

---

### 3.3 Replace Print Statements with Logging - DONE

**File:** `cli/main.py:19-25`

```python
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stderr)]
)
```

---

### 3.4 Add JSON Output Mode - DONE

**Files:** `cli/main.py:51`, `cli/direct.py:38`

```python
json_output: bool = typer.Option(False, "--json", help="Output result as JSON"),
```

---

### 3.5 Add Progress Indicators - DONE

**File:** `cli/direct.py:14, 143-150`

Rich progress bars implemented for generation and PDF extraction.

---

## Phase 4: Testing Improvements - COMPLETE

### 4.1 Add Pytest Fixtures - DONE

**File:** `tests/conftest.py`

Created with `mock_client_class`, `mock_session`, and `sample_image_response` fixtures.

---

### 4.2 Add CLI Command Tests - DONE

**File:** `tests/test_cli.py`

Created with tests for: `version`, `models`, `prompts`, `generate --help`, and missing args validation.

---

### 4.3 Add Error Scenario Tests - DONE

**File:** `tests/test_client.py`

Tests added for:
- API key validation (`test_client_initialization_no_key_no_env`)
- Input validation (`test_generate_image_validation`)
- API error handling (`test_api_error_handling`)

---

## Additional Fixes Applied

- [x] Fixed deprecated Streamlit `use_column_width` -> `use_container_width` in `web/app.py`
- [x] Fixed YAML syntax error in `knowledge/models/qwen3-vl-32b-instruct.yaml`

---

## Verification Checklist - ALL PASSED

### Phase 1 Complete
```bash
python -c "from src.client import OpenRouterClient"  # OK
python -c "from src.config import settings"          # OK
python -c "from src.models import ImageUrl"          # OK
pytest tests/ -v                                     # 15 tests passed
python -m cli.main --help                            # OK
```

### Phase 2 Complete
```bash
# API key validation works
python -c "from src.client import OpenRouterClient; OpenRouterClient()"
# Raises: ValueError: API key required...
```

### Phase 3 Complete
```bash
python -m cli.main generate --help
# Shows: --reference, --count, --json options
```

### Phase 4 Complete
```bash
pytest tests/ -v
# All 15 tests pass
```

---

## Usage Examples

```bash
# Basic generation
python -m cli.main generate --model "google/gemini-2.5-flash-image" --prompt "A sunset"

# Generate 2 variations with reference image
python -m cli.main generate --prompt "Cyberpunk city" --count 2 --reference ./ref.jpg

# Output JSON for scripting
python -m cli.main generate --prompt "Logo" --json

# Run tests
pytest tests/ -v
```

---

## Summary

| Phase | Status | Items |
|-------|--------|-------|
| Phase 1: Critical Fixes | COMPLETE | 5/5 |
| Phase 2: Error Handling | COMPLETE | 5/5 |
| Phase 3: CLI Features | COMPLETE | 5/5 |
| Phase 4: Testing | COMPLETE | 3/3 |
| **Total** | **COMPLETE** | **18/18** |

---

*Document verified on December 25, 2025 - All development tasks completed*
