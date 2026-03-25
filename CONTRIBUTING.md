# Contributing to Fast-SQL

Thank you for your interest in contributing! We welcome contributions from the community.

## Table of Contents

- [Getting Started](#getting-started)
- [Development Process](#development-process)
- [Testing](#testing)
- [Code Style](#code-style)
- [Commit Guidelines](#commit-guidelines)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)

---

## Getting Started

### Prerequisites

- Node.js 16.x or higher
- Python 3.9 or higher
- Git
- VS Code
- An LLM API key (OpenAI, Groq, etc.)

### Setting Up Your Development Environment

1. **Fork and clone the repository:**
   ```bash
   git clone https://github.com/your-org/fast-sql.git
   cd fast-sql
   ```

2. **Install dependencies:**
   ```bash
   npm install

   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

4. **Compile and run tests:**
   ```bash
   npm run compile
   pytest
   ```

See [README.md](README.md) for full setup instructions and architecture details.

---

## Development Process

### Branching Strategy

- `main`: Production-ready code
- `feature/*`: New features
- `bugfix/*`: Bug fixes
- `docs/*`: Documentation updates
- `refactor/*`: Code refactoring

---

## Testing

Run tests before submitting a PR. See [README.md#testing](README.md#testing) for the full test commands.

When adding new features, include tests:

1. **Performance Tests** (`tests/test_main.py`): Ensure completions are fast
2. **Accuracy Tests** (`tests/test_accuracy.py`): Validate correctness
3. **Integration Tests** (`tests/test_nudging.py`): Test real-world scenarios

Example test:

```python
def test_my_new_feature():
    """Test description."""
    input_data = {"textUpToCursor": "SELECT * FROM cus"}
    result = generate_completion(input_data)
    assert result in ["customers"]
```

---

## Code Style

### Python

```bash
black src/backend/    # Format code
pylint src/backend/   # Lint
isort src/backend/    # Sort imports
```

### TypeScript

```bash
npm run lint          # Lint
```

### Key Guidelines

- Use meaningful variable names
- Write docstrings for functions
- Keep functions focused and small
- Follow existing patterns in the codebase

---

## Commit Guidelines

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<scope>): <subject>
```

**Types**: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

**Examples:**
```
feat(backend): add support for PostgreSQL schema
fix(extension): resolve completion item duplication
docs(readme): update installation instructions
test(accuracy): add tests for JOIN conditions
```

---

## Pull Request Process

1. **Update your branch and run checks:**
   ```bash
   git checkout main && git pull origin main
   git checkout feature/my-feature && git rebase main
   pytest
   npm run compile
   ```

2. **Push and open a PR:**
   ```bash
   git push origin feature/my-feature
   ```

3. **PR checklist:**
   - [ ] Tests pass
   - [ ] Added tests for new functionality
   - [ ] Updated README.md if adding features
   - [ ] Updated CLAUDE.md if changing architecture
   - [ ] No new warnings from lint

4. Maintainers will review within 3-5 business days.

---

## Reporting Bugs

Open a GitHub issue with the `[BUG]` prefix. Include:

```markdown
## Bug Description
## Steps to Reproduce
## Expected Behavior
## Actual Behavior
## Environment (OS, VS Code version, Python version)
## Logs (relevant lines from llm_calls.log)
```

---

## Suggesting Features

Open a GitHub issue with the `[FEATURE]` prefix. Include:

```markdown
## Feature Description
## Use Case
## Proposed Solution
## Alternatives Considered
```

---

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
