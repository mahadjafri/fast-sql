# Contributing to Trino V-Fast

Thank you for your interest in contributing to Trino V-Fast! We welcome contributions from the community.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Process](#development-process)
- [Testing](#testing)
- [Code Style](#code-style)
- [Commit Guidelines](#commit-guidelines)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)

---

## Code of Conduct

This project adheres to a code of conduct that we expect all contributors to follow. Please be respectful and constructive in all interactions.

### Our Standards

- **Be Respectful**: Treat everyone with respect and kindness
- **Be Collaborative**: Work together and help each other
- **Be Professional**: Keep discussions focused and constructive
- **Be Inclusive**: Welcome diverse perspectives and experiences

---

## Getting Started

### Prerequisites

Before you begin, ensure you have:

- Node.js 16.x or higher
- Python 3.8 or higher
- Git
- VS Code (for testing the extension)
- An LLM API key (OpenAI, Groq, etc.)

### Setting Up Your Development Environment

1. **Fork and clone the repository:**
   ```bash
   git clone https://github.com/yourusername/trino-v-fast.git
   cd trino-v-fast
   ```

2. **Install dependencies:**
   ```bash
   # Node.js dependencies
   npm install

   # Python dependencies
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

4. **Compile TypeScript:**
   ```bash
   npm run compile
   ```

5. **Run tests:**
   ```bash
   pytest
   ```

---

## Development Process

### Branching Strategy

We use a simple branching model:

- `main`: Production-ready code
- `feature/*`: New features
- `bugfix/*`: Bug fixes
- `docs/*`: Documentation updates
- `refactor/*`: Code refactoring

### Creating a Branch

```bash
# For a new feature
git checkout -b feature/my-amazing-feature

# For a bug fix
git checkout -b bugfix/fix-completion-issue

# For documentation
git checkout -b docs/update-readme
```

---

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run specific test suite
pytest tests/test_main.py
pytest tests/test_accuracy.py
pytest tests/test_nudging.py

# Run with coverage
pytest --cov=src/backend --cov-report=html

# Run with verbose output
pytest -v -s
```

### Writing Tests

When adding new features, please include tests:

1. **Performance Tests** (`tests/test_main.py`): Ensure completions are fast
2. **Accuracy Tests** (`tests/test_accuracy.py`): Validate correctness
3. **Integration Tests** (`tests/test_nudging.py`): Test real-world scenarios

Example test:

```python
def test_my_new_feature():
    """Test description."""
    input_data = {"textUpToCursor": "SELECT * FROM cus"}
    result = generate_completion(input_data)
    assert result == "customers"
```

---

## Code Style

### Python

We follow PEP 8 with some customizations:

```bash
# Format code
black src/backend/

# Check linting
pylint src/backend/

# Sort imports
isort src/backend/
```

### TypeScript

We follow standard TypeScript conventions:

```bash
# Lint code
npm run lint

# Format code
npm run format  # (if configured)
```

### Key Guidelines

- Use meaningful variable names
- Write docstrings for functions
- Keep functions focused and small
- Add comments for complex logic
- Follow existing patterns in the codebase

---

## Commit Guidelines

We follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: A new feature
- `fix`: A bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples

```bash
feat(backend): add support for PostgreSQL schema

Added parsing for PostgreSQL-specific data types and functions.
Includes updated prompt templates and schema definitions.

Closes #123

---

fix(extension): resolve completion item duplication

Fixed issue where completions appeared multiple times due to
race condition in debouncing logic.

Fixes #456

---

docs(readme): update installation instructions

Added troubleshooting section and clarified VS Code settings
configuration steps.

---

test(accuracy): add tests for JOIN conditions

Added 5 new test cases covering complex multi-table JOIN scenarios.
```

---

## Pull Request Process

### Before Submitting

1. **Update your branch:**
   ```bash
   git checkout main
   git pull origin main
   git checkout feature/my-feature
   git rebase main
   ```

2. **Run tests:**
   ```bash
   pytest
   npm run compile
   ```

3. **Check code style:**
   ```bash
   black src/backend/
   pylint src/backend/
   npm run lint
   ```

4. **Update documentation:**
   - Update README.md if adding features
   - Add/update docstrings
   - Update CLAUDE.md if changing architecture

### Submitting a Pull Request

1. **Push your branch:**
   ```bash
   git push origin feature/my-feature
   ```

2. **Create Pull Request:**
   - Go to GitHub and click "New Pull Request"
   - Select your branch
   - Fill out the PR template

3. **PR Template:**
   ```markdown
   ## Description
   Brief description of changes

   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Breaking change
   - [ ] Documentation update

   ## Testing
   - [ ] Tests pass locally
   - [ ] Added new tests
   - [ ] Manual testing completed

   ## Checklist
   - [ ] Code follows style guidelines
   - [ ] Self-reviewed code
   - [ ] Commented complex code
   - [ ] Updated documentation
   - [ ] No new warnings
   ```

4. **Review Process:**
   - Maintainers will review within 3-5 business days
   - Address feedback and push updates
   - Once approved, maintainers will merge

---

## Reporting Bugs

### Before Reporting

1. **Check existing issues**: Search for similar issues
2. **Verify it's a bug**: Test with latest version
3. **Gather information**: Error messages, logs, screenshots

### Bug Report Template

```markdown
## Bug Description
Clear description of the bug

## Steps to Reproduce
1. Step 1
2. Step 2
3. Step 3

## Expected Behavior
What you expected to happen

## Actual Behavior
What actually happened

## Environment
- OS: Windows/macOS/Linux
- VS Code Version: 1.x.x
- Extension Version: 1.x.x
- Python Version: 3.x.x
- Node Version: 16.x.x

## Logs
```
Paste relevant logs from llm_calls.log
```

## Screenshots
If applicable, add screenshots
```

### Where to Report

- **GitHub Issues**: https://github.com/yourusername/trino-v-fast/issues
- Include `[BUG]` prefix in title

---

## Suggesting Features

### Feature Request Template

```markdown
## Feature Description
Clear description of the proposed feature

## Use Case
Why is this feature needed? What problem does it solve?

## Proposed Solution
How you think it should work

## Alternatives Considered
Other approaches you've thought about

## Additional Context
Any other relevant information
```

### Where to Suggest

- **GitHub Issues**: https://github.com/yourusername/trino-v-fast/issues
- Include `[FEATURE]` prefix in title

---

## Development Tips

### Debugging the Extension

1. **Enable logging:**
   Check `llm_calls.log` for AI reasoning and API calls

2. **VS Code Extension Debugging:**
   - Press `F5` to launch Extension Development Host
   - Set breakpoints in TypeScript code
   - Use `console.log()` and check Debug Console

3. **Python Backend Debugging:**
   - Add `logger.info()` statements
   - Check stderr output in VS Code Debug Console
   - Test directly: `echo '{"textUpToCursor":"SELECT * FROM"}' | python src/backend/main.py`

### Common Issues

| Issue | Solution |
|-------|----------|
| Tests failing | Ensure `.env` is configured, API key is valid |
| Import errors | Check `sys.path` modifications in tests |
| Extension not loading | Verify `package.json` activation events |
| Slow completions | Reduce `LLM_MAX_TOKENS`, check network latency |

---

## Questions?

If you have questions:

- **GitHub Discussions**: For general questions and ideas
- **GitHub Issues**: For specific bugs or feature requests
- **Code Comments**: For implementation details, check inline comments

---

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

## Acknowledgments

Thank you for contributing to Trino V-Fast! Your efforts help make this project better for everyone.

---

**Happy Coding!** 🎉
