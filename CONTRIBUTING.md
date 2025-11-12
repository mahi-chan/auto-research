# Contributing to Auto-Research

Thank you for considering contributing to Auto-Research! This document provides guidelines and instructions for contributing.

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Python version and OS
- Relevant logs or error messages

### Suggesting Features

Feature requests are welcome! Please include:
- Use case and motivation
- Proposed solution or API
- Alternative approaches considered
- Willingness to implement

### Code Contributions

1. **Fork the repository**

2. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Write clean, documented code
   - Follow PEP 8 style guide
   - Add type hints
   - Include docstrings

4. **Test your changes**
   ```bash
   pytest tests/
   ```

5. **Commit with clear messages**
   ```bash
   git commit -m "Add feature: descriptive message"
   ```

6. **Push and create pull request**
   ```bash
   git push origin feature/your-feature-name
   ```

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/auto-research.git
cd auto-research

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .
pip install -r requirements-dev.txt

# Run tests
pytest tests/
```

## Code Style

- Follow PEP 8
- Use type hints
- Maximum line length: 100 characters
- Use docstrings (Google style)

Example:
```python
def extract_metrics(
    self,
    stdout: str,
    work_dir: Path
) -> Dict[str, Any]:
    """Extract metrics from experiment output.

    Args:
        stdout: Standard output from experiment
        work_dir: Working directory path

    Returns:
        Dictionary of extracted metrics

    Raises:
        ValueError: If metrics cannot be parsed
    """
    pass
```

## Testing

- Write tests for new features
- Maintain existing test coverage
- Use pytest framework
- Mock external APIs (OpenAI, ArXiv, etc.)

## Documentation

- Update README.md for major features
- Add docstrings to all public functions
- Update QUICKSTART.md if usage changes
- Add examples to `examples/` directory

## Areas for Contribution

### High Priority
- [ ] Support for more LLM providers (Anthropic, local models)
- [ ] Better PDF parsing for complex layouts
- [ ] Experiment visualization dashboard
- [ ] Automated testing suite
- [ ] Integration with experiment tracking tools (MLflow, Weights & Biases)

### Medium Priority
- [ ] Support for more paper sources (PDF URLs, Google Scholar)
- [ ] Better error handling and recovery
- [ ] Progress saving and resuming
- [ ] Multi-paper comparison features
- [ ] Citation graph analysis

### Low Priority
- [ ] Web interface
- [ ] Mobile app
- [ ] Cloud deployment guides
- [ ] More example notebooks
- [ ] Video tutorials

## Questions?

Feel free to:
- Open an issue for questions
- Start a discussion
- Reach out to maintainers

Thank you for contributing! 🚀
