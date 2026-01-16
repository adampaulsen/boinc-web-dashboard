# Contributing to BOINC Web Dashboard

Thank you for your interest in contributing to BOINC Web Dashboard! This document provides guidelines and instructions for contributing.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in [Issues](https://github.com/yourusername/boinc-web-dashboard/issues)
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version, BOINC version)
   - Relevant logs or error messages

### Suggesting Features

1. Check if the feature has already been suggested
2. Create an issue describing:
   - The feature and its use case
   - How it would benefit users
   - Any implementation ideas (optional)

### Code Contributions

1. **Fork the repository**
2. **Create a feature branch**:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**:
   - Follow the code style guidelines below
   - Add tests for new functionality
   - Update documentation as needed
4. **Test your changes**:
   ```bash
   pytest tests/ -v
   ```
5. **Commit your changes**:
   ```bash
   git commit -m "Add: Description of your changes"
   ```
6. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```
7. **Create a Pull Request**

## Code Style Guidelines

### Python Style

- Follow PEP 8 style guide
- Use 4 spaces for indentation (no tabs)
- Maximum line length: 100 characters
- Use descriptive variable and function names
- Add docstrings to all functions and classes

### Import Organization

```python
# Standard library imports
import os
import sys

# Third-party imports
from flask import Flask
from flask_caching import Cache

# Local application imports
from .utils.config import get_config
from .api.data import get_data
```

### Function Documentation

```python
def function_name(param1, param2):
    """
    Brief description of the function.
    
    Args:
        param1: Description of param1
        param2: Description of param2
    
    Returns:
        Description of return value
    
    Raises:
        ExceptionType: When this exception is raised
    """
    pass
```

## Testing Requirements

- All new features must include tests
- Aim for high test coverage
- Tests should be in `tests/` directory
- Use pytest fixtures from `tests/conftest.py`

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_api.py -v

# Run with coverage
pytest tests/ --cov=boinc_monitor --cov-report=html
```

## Pull Request Process

1. **Update Documentation**: Update README.md, DEVELOPER_CONTEXT.md, or other docs as needed
2. **Add Tests**: Ensure all new code is tested
3. **Update CHANGELOG**: Add entry describing your changes (if applicable)
4. **Ensure Tests Pass**: All tests must pass before merging
5. **Code Review**: Address any feedback from reviewers

### PR Title Format

- `Add: Feature description` - For new features
- `Fix: Bug description` - For bug fixes
- `Update: Change description` - For updates to existing features
- `Docs: Documentation change` - For documentation only changes

## Development Setup

See the [Development section](README.md#development) in README.md for setup instructions.

## Questions?

If you have questions about contributing, please:
- Open an issue with the `question` label
- Check existing documentation in `docs/DEVELOPER_CONTEXT.md`

Thank you for contributing to BOINC Web Dashboard!
