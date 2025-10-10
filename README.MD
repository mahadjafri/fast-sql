# SQL Intelligent Autocomplete

<div align="center">

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![TypeScript](https://img.shields.io/badge/typescript-5.0+-blue.svg)
![VS Code](https://img.shields.io/badge/VS%20Code-1.75+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Tests](https://img.shields.io/badge/tests-passing-brightgreen.svg)

**AI-Powered, Schema-Aware SQL Autocompletion for VS Code**

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Architecture](#-architecture) • [Testing](#-testing) • [Contributing](#-contributing)

</div>

---

## 📖 Overview

SQL Intelligent Autocomplete is a VS Code extension that provides intelligent, context-aware SQL completions using a hybrid TypeScript frontend and Python AI backend architecture. The extension understands your database schema and provides smart suggestions as you write SQL queries.

### Why This Extension?

- **Schema-Aware**: Understands table relationships and foreign keys
- **Context-Sensitive**: Analyzes partial queries to provide relevant suggestions
- **Fast & Efficient**: Optimized prompting and debouncing for quick responses
- **Transparent AI**: Detailed logging of AI reasoning for debugging
- **Flexible**: Works with multiple LLM providers (OpenAI, Groq, local models)

---

## ✨ Features

### Core Capabilities

- **Smart Table Completion**: Type partial table names and get instant suggestions
- **Column Suggestions**: Context-aware column recommendations based on table aliases
- **JOIN Assistance**: Automatic generation of JOIN conditions based on schema relationships
- **WHERE Clause Help**: Intelligent column suggestions in WHERE clauses
- **Aggregate Functions**: Smart completions for GROUP BY, HAVING, ORDER BY
- **Complex Query Support**: CTEs, subqueries, window functions, and more

### Technical Features

- **Structured JSON Responses**: LLM returns detailed reasoning for each suggestion
- **Comprehensive Logging**: Debug AI decisions via `llm_calls.log`
- **Performance Optimized**: 300ms debouncing, token limits, and request filtering
- **Trino SQL Dialect**: Optimized for Trino, extensible to other dialects

---

## 📋 Prerequisites

Before installing this extension, ensure you have:

- **Node.js**: Version 16.x or higher
- **npm**: Version 8.x or higher
- **Python**: Version 3.8 or higher
- **VS Code**: Version 1.75.0 or higher
- **LLM API Key**: From OpenAI, Groq, or similar provider

---

## 🚀 Installation

### For Development

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/trino-v-fast.git
   cd trino-v-fast
   ```

2. **Install Node.js dependencies:**
   ```bash
   npm install
   ```

3. **Create Python virtual environment:**
   ```bash
   python -m venv .venv

   # On Windows:
   .venv\Scripts\activate

   # On macOS/Linux:
   source .venv/bin/activate
   ```

4. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure environment variables:**

   Create a `.env` file in the root directory:
   ```env
   LLM_API_KEY=your_api_key_here
   LLM_API_BASE_URL=https://api.groq.com/openai/v1
   LLM_MODEL_NAME=llama3-8b-8192
   SQL_DIALECT=Trino
   LLM_MAX_TOKENS=50
   LLM_TEMPERATURE=0.1
   ```

6. **Compile TypeScript:**
   ```bash
   npm run compile
   ```

7. **Configure VS Code settings:**

   Open VS Code settings (`.vscode/settings.json`) and add:
   ```json
   {
     "sql-ai.pythonPath": "/absolute/path/to/.venv/Scripts/python.exe",
     "sql-ai.scriptPath": "/absolute/path/to/src/backend/main.py"
   }
   ```

8. **Launch the extension:**

   Press `F5` in VS Code to open the Extension Development Host.

---

## 💡 Usage

### Basic Usage

1. Open a `.sql` file in VS Code
2. Start typing your SQL query
3. Suggestions appear automatically as you type
4. Press `Tab` or `Enter` to accept a suggestion

### Example Scenarios

**Table Name Completion:**
```sql
SELECT * FROM cust
# Suggests: customers
```

**Column Suggestions:**
```sql
SELECT * FROM customers WHERE c.
# Suggests: customer_id, first_name, last_name, email, etc.
```

**JOIN Conditions:**
```sql
SELECT * FROM customers c JOIN orders o ON
# Suggests: c.customer_id = o.customer_id
```

**Complex Queries:**
```sql
SELECT product_name, category, price, RANK() OVER (PARTITION BY category ORDER BY
# Suggests: price DESC, price ASC, etc.
```

---

## 🏗️ Architecture

### System Overview

```
┌─────────────────────┐
│   VS Code Editor    │
│   (.sql file)       │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  TypeScript         │
│  Extension          │
│  (src/extension.ts) │
└──────────┬──────────┘
           │ JSON via stdin/stdout
           ▼
┌─────────────────────┐
│  Python Backend     │
│  (src/backend/      │
│   main.py)          │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  LLM API            │
│  (OpenAI/Groq/etc)  │
└─────────────────────┘
```

### Communication Flow

1. User types in `.sql` file
2. TypeScript captures text up to cursor (with 300ms debounce)
3. Extension spawns Python process, sends JSON:
   ```json
   {
     "textUpToCursor": "SELECT * FROM cust",
     "fullText": "...",
     "cursorOffset": 123
   }
   ```
4. Python constructs prompt with schema context
5. LLM generates structured JSON response:
   ```json
   {
     "thought_process": "User is typing a table name...",
     "identified_operation": "TABLE_COMPLETION",
     "tables_considered": ["customers"],
     "suggestions": ["customers", "customer_id"]
   }
   ```
6. Python returns best suggestion to stdout
7. TypeScript displays as CompletionItem

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| **Extension** | `src/extension.ts` | VS Code integration, completion provider |
| **Backend** | `src/backend/main.py` | AI logic, LLM communication |
| **Schema** | `src/backend/main.py` | Database schema definition |
| **Tests** | `tests/` | Performance, accuracy, and integration tests |
| **Logs** | `llm_calls.log` | Detailed AI reasoning and debugging |

---

## 🧪 Testing

### Test Suites

The project includes three comprehensive test suites:

1. **Performance Tests** (`tests/test_main.py`)
   - Ensures completions return within 3 seconds
   - Tests both basic and advanced SQL queries

2. **Accuracy Tests** (`tests/test_accuracy.py`)
   - Validates suggestions match expected schema elements
   - Tests column, table, and JOIN completions

3. **Nudging Tests** (`tests/test_nudging.py`)
   - Multi-step scenarios simulating user interaction
   - Tests AI's ability to refine suggestions with more context

### Running Tests

```bash
# Run all tests
pytest

# Run specific test suite
pytest tests/test_main.py
pytest tests/test_accuracy.py
pytest tests/test_nudging.py

# Run with verbose output
pytest -v -s

# Run with coverage
pytest --cov=src/backend
```

### Test Example

```python
# Performance test
def test_completion_performance(test_name, input_json):
    input_data = json.loads(input_json)
    start_time = time.monotonic()
    suggestion = generate_completion(input_data)
    duration = time.monotonic() - start_time

    assert duration < 3.0  # Must complete within 3 seconds
```

---

## ⚙️ Configuration

### Environment Variables

All configuration is managed via `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_API_KEY` | *Required* | API key for LLM provider |
| `LLM_API_BASE_URL` | `https://api.groq.com/openai/v1` | LLM API endpoint |
| `LLM_MODEL_NAME` | `llama3-8b-8192` | Model to use |
| `SQL_DIALECT` | `Trino` | SQL dialect for prompts |
| `LLM_MAX_TOKENS` | `50` | Max completion tokens |
| `LLM_TEMPERATURE` | `0.1` | LLM temperature (0.0-1.0) |

### VS Code Settings

Required settings in `.vscode/settings.json`:

```json
{
  "sql-ai.pythonPath": "/path/to/python",
  "sql-ai.scriptPath": "/path/to/src/backend/main.py"
}
```

### Database Schema

The schema is defined in `src/backend/main.py`. To add tables:

```python
DATABASE_SCHEMA = """
Tables:
- customers (customer_id, first_name, last_name, email, phone, created_at, country, city)
- orders (order_id, customer_id→customers, order_date, total_amount, status, shipping_address)
- your_new_table (id, column1, column2, foreign_key→other_table)
"""
```

---

## 🐛 Debugging

### View AI Reasoning

Check `llm_calls.log` for detailed information:

```
=== AI REASONING ANALYSIS ===
Thought Process: User is writing a JOIN clause between customers and orders...
Identified Operation: JOIN_CONDITION
Tables Considered: ['customers', 'orders']
All Suggestions: ['c.customer_id = o.customer_id', 'c.customer_id = o.customer_id WHERE']
Selected Best Suggestion: 'c.customer_id = o.customer_id'
```

### Common Issues

| Issue | Solution |
|-------|----------|
| No completions showing | Check VS Code settings for correct `pythonPath` and `scriptPath` |
| Slow completions | Reduce `LLM_MAX_TOKENS` or use faster model |
| Wrong suggestions | Review `llm_calls.log` to see AI reasoning |
| Python process timeout | Increase timeout in `extension.ts` (default: 20s) |

---

## 🔧 Development

### Project Structure

```
trino-v-fast/
├── src/
│   ├── extension.ts          # VS Code extension entry point
│   └── backend/
│       ├── main.py            # Python AI backend
│       └── __init__.py
├── tests/
│   ├── test_main.py           # Performance tests
│   ├── test_accuracy.py       # Accuracy tests
│   ├── test_nudging.py        # Multi-step interaction tests
│   └── __init__.py
├── docs/                      # Additional documentation
├── .vscode/                   # VS Code configuration
├── package.json               # Node.js dependencies
├── tsconfig.json              # TypeScript configuration
├── requirements.txt           # Python dependencies
├── .gitignore
├── .env.example               # Environment template
├── CLAUDE.md                  # Claude Code instructions
├── CONTRIBUTING.md            # Contribution guidelines
├── LICENSE
└── README.md
```

### Development Commands

```bash
# TypeScript Development
npm run compile          # Compile TypeScript
npm run watch            # Watch mode for development
npm run lint             # Lint TypeScript code

# Python Development
pytest                   # Run tests
pytest -v -s            # Verbose test output
black src/backend/      # Format Python code
pylint src/backend/     # Lint Python code

# Build Extension
vsce package            # Package as .vsix file
```

### Adding Features

1. **New LLM Provider**: Update `src/backend/main.py` - modify client initialization
2. **New SQL Dialect**: Change `SQL_DIALECT` environment variable
3. **New Tables**: Update `DATABASE_SCHEMA` in `main.py`
4. **Custom Prompts**: Edit `construct_prompt()` function

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

### Quick Start

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Run tests: `pytest`
5. Commit your changes: `git commit -m 'Add amazing feature'`
6. Push to branch: `git push origin feature/amazing-feature`
7. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Built with [OpenAI API](https://openai.com/) and [Groq](https://groq.com/)
- Inspired by GitHub Copilot and TabNine
- Uses VS Code Extension API

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/trino-v-fast/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/trino-v-fast/discussions)
- **Documentation**: Check `llm_calls.log` for debugging

---

<div align="center">

**Made with ❤️ for the SQL community**

[⬆ back to top](#sql-intelligent-autocomplete)

</div>
