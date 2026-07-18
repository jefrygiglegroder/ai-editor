# Development Contributing Guide

## Setting Up Development Environment

### Prerequisites
- Python 3.12+
- Git
- FFmpeg
- CUDA toolkit (optional, for GPU support)

### Initial Setup

```bash
# Clone repository
git clone https://github.com/jefrygiglegroder/ai-editor.git
cd ai-editor

# Create virtual environment
python3.12 -m venv venv
source venv/bin/activate

# Install in development mode
pip install -e ".[dev]"
```

## Code Standards

### Style Guide
- Follow PEP 8
- Use type hints everywhere
- Line length: 100 characters
- Black for formatting
- isort for imports

### Running Quality Checks

```bash
# Format code
black .
isort .

# Lint
flake8 . --max-line-length=100

# Type checking
mypy .

# Run tests
pytest
pytest --cov  # With coverage report
```

## Testing

### Test Organization
- Unit tests in `tests/test_*.py`
- Use pytest fixtures from `conftest.py`
- Target 80%+ code coverage

### Running Tests

```bash
# All tests
pytest

# Specific test file
pytest tests/test_config.py

# Specific test
pytest tests/test_config.py::test_settings_initialization

# With coverage
pytest --cov=. --cov-report=html
```

## Architecture Guidelines

### Modules and Responsibilities

- **config/**: Settings and configuration
- **core/**: Data types, exceptions, logging
- **storage/**: Database models and access
- **processing/**: Video, audio, speech, vision processing
- **analysis/**: Story and pacing analysis
- **suggestions/**: Edit suggestion generation
- **export/**: Export to various formats
- **pipeline/**: Orchestration of processing steps
- **ui/**: PySide6 GUI application

### Design Principles

1. **Single Responsibility**: Each module has one clear purpose
2. **Dependency Injection**: Pass dependencies rather than creating them
3. **Type Safety**: Use type hints and validation
4. **Error Handling**: Catch and handle errors appropriately
5. **Logging**: Log important events and errors

## Adding New Features

### Checklist
1. Create feature branch: `git checkout -b feature/your-feature`
2. Implement feature following code standards
3. Add unit tests with >80% coverage
4. Update type hints
5. Add docstrings
6. Run all quality checks
7. Update README if needed
8. Commit with clear message
9. Push and open pull request

### Example: Adding a New Processor

```python
# processing/new_processor.py
from loguru import logger
from config.settings import Settings
from core.exceptions import ProcessingError

class NewProcessor:
    """Description of processor."""
    
    def __init__(self, settings: Settings) -> None:
        """Initialize processor."""
        self.settings = settings
    
    def process(self, input_data: dict) -> dict:
        """Process input data."""
        try:
            # Implementation
            result = {}
            logger.info("Processing completed")
            return result
        except Exception as e:
            logger.error(f"Processing failed: {e}")
            raise ProcessingError(f"Failed to process: {e}")
```

Then add tests:

```python
# tests/test_new_processor.py
import pytest
from processing.new_processor import NewProcessor

def test_processor_initialization(test_settings):
    processor = NewProcessor(test_settings)
    assert processor is not None
```

## Performance Optimization

### Profiling

```bash
python -m cProfile -s cumtime main.py video.mp4
```

### Memory Optimization
- Use generators for large datasets
- Stream video/audio instead of loading fully
- Cache results appropriately
- Clean up temporary files

## Documentation

### Code Documentation
- Use docstrings for modules, classes, and functions
- Include type hints
- Provide examples in docstrings

### Example

```python
def analyze_content(content: str) -> dict[str, float]:
    """Analyze content and return scores.
    
    Args:
        content: The content to analyze.
        
    Returns:
        Dictionary with analysis scores.
        
    Raises:
        ValueError: If content is empty.
        
    Example:
        >>> scores = analyze_content("hello world")
        >>> scores['sentiment'] > 0.0
        True
    """
    pass
```

## Release Process

1. Update version in `setup.py`
2. Update CHANGELOG
3. Create release branch
4. Tag release: `git tag v1.0.0`
5. Push tag: `git push origin v1.0.0`
6. Build distribution: `python setup.py sdist bdist_wheel`
7. Upload to PyPI (when ready)

## Getting Help

- Check existing issues
- Read documentation in Wiki
- Ask in GitHub Discussions
- Review existing code examples
