# Fast-SQL

<div align="center">

![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![TypeScript](https://img.shields.io/badge/typescript-5.0+-blue.svg)
![VS Code](https://img.shields.io/badge/VS%20Code-1.75+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

**AI-Powered, Schema-Aware SQL Autocompletion for VS Code**

[Features](#features) | [Installation](#installation) | [Usage](#usage) | [Architecture](#architecture) | [Testing](#testing) | [Contributing](#contributing)

</div>

---

## Overview

Fast-SQL is a VS Code extension that provides intelligent, context-aware SQL completions using a hybrid TypeScript frontend and Python AI backend. It understands your database schema and provides smart inline ghost-text suggestions (like Copilot) as you write SQL queries.

### Why Fast-SQL?

- **Schema-Aware**: Understands table relationships and foreign keys
- **Context-Sensitive**: Analyzes partial queries to provide relevant suggestions
- **Inline Ghost Text**: Copilot-style inline suggestions, not a dropdown menu
- **Persistent Backend**: Single long-lived Python process for low-latency completions
- **Transparent AI**: Detailed logging of AI reasoning for debugging
- **Flexible**: Works with multiple LLM providers (OpenAI, Groq, local models)

---

## Features

### Core Capabilities

- **Smart Table Completion**: Type partial table names and get instant suggestions
- **Column Suggestions**: Context-aware column recommendations based on table aliases
- **JOIN Assistance**: Automatic generation of JOIN conditions based on schema relationships
- **WHERE Clause Help**: Intelligent column suggestions in WHERE clauses
- **Aggregate Functions**: Smart completions for GROUP BY, HAVING, ORDER BY
- **Complex Query Support**: CTEs, subqueries, window functions, and more

### Technical Features

- **Inline Completions**: Ghost text appears inline as you type (InlineCompletionItemProvider)
- **Structured JSON Responses**: LLM returns detailed reasoning for each suggestion
- **Schema Validation**: Suggestions are validated against the known schema before display
- **Pre-parsed Context**: Table aliases and bindings are pre-computed and fed to the LLM
- **Comprehensive Logging**: Debug AI decisions via `llm_calls.log`
- **Trino SQL Dialect**: Optimized for Trino, extensible to other dialects

---

## Prerequisites

- **Node.js**: Version 16.x or higher
- **Python**: Version 3.9 or higher
- **VS Code**: Version 1.75.0 or higher
- **LLM API Key**: From OpenAI, Groq, or similar provider

---

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-org/fast-sql.git
   cd fast-sql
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

   Copy `.env.example` to `.env` and fill in your API key:
   ```bash
   cp .env.example .env
   ```

   At minimum, set:
   ```env
   LLM_API_KEY=your_api_key_here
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

## Usage

### Basic Usage

1. Open a `.sql` file in VS Code
2. Start typing your SQL query
3. Inline ghost text suggestions appear as you type
4. Press `Tab` to accept a suggestion

### Example Scenarios

**Table Name Completion:**
```sql
SELECT * FROM cust
-- Ghost text: customers
```

**Column Suggestions:**
```sql
SELECT * FROM customers WHERE c.
-- Ghost text: customer_id
```

**JOIN Conditions:**
```sql
SELECT * FROM customers c JOIN orders o ON
-- Ghost text: c.customer_id = o.customer_id
```

---

## Architecture

### System Overview

```
+-----------------------+
|   VS Code Editor      |
|   (.sql file)         |
+-----------+-----------+
            |
            v
+-----------------------+
|  TypeScript Extension |
|  (InlineCompletion    |
|   ItemProvider)       |
+-----------+-----------+
            | NDJSON via stdin/stdout
            v
+-----------------------+
|  Python Backend       |
|  (persistent process) |
+-----------+-----------+
            |
            v
+-----------------------+
|  LLM API              |
|  (OpenAI/Groq/etc)    |
+-----------------------+
```

### Communication Flow

1. User types in a `.sql` file
2. TypeScript extension captures text up to cursor
3. Extension sends NDJSON request to the persistent Python process:
   ```json
   {"requestId": "req_1", "textUpToCursor": "SELECT * FROM cust", "fullText": "...", "cursorOffset": 123}
   ```
4. Python pre-parses table aliases/bindings, constructs prompt with schema context
5. LLM generates structured JSON response with reasoning and suggestions
6. Python validates suggestions against the schema, returns best match:
   ```json
   {"requestId": "req_1", "suggestion": "customers"}
   ```
7. TypeScript displays as inline ghost text

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| **Extension** | `src/extension.ts` | VS Code inline completion provider, persistent process manager |
| **Backend** | `src/backend/main.py` | NDJSON request loop, LLM calls, schema validation |
| **Prompts** | `src/backend/create_prompts.py` | Prompt construction with few-shot examples |
| **Utilities** | `src/backend/utils.py` | SQL alias parsing, context detection |
| **Schema** | `src/backend/main.py` | Database schema definition + validation dict |
| **Tests** | `tests/` | Performance, accuracy, and integration tests |
| **Logs** | `llm_calls.log` | Detailed AI reasoning and debugging |

---

## Testing

### Test Suites

1. **Performance Tests** (`tests/test_main.py`)
   - Ensures completions return within 3 seconds

2. **Accuracy Tests** (`tests/test_accuracy.py`)
   - Validates suggestions match expected schema elements

3. **Nudging Tests** (`tests/test_nudging.py`)
   - Multi-step scenarios simulating user interaction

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

---

## Configuration

### Environment Variables

All configuration is managed via `.env` file:

| Variable | Default | Description |
|----------|---------|-------------|
| `LLM_API_KEY` | *Required* | API key for LLM provider |
| `LLM_API_BASE_URL` | `https://api.groq.com/openai/v1` | LLM API endpoint |
| `LLM_MODEL_NAME` | `llama3-8b-8192` | Model to use |
| `SQL_DIALECT` | `Trino` | SQL dialect for prompts |
| `LLM_MAX_TOKENS` | `100` | Max completion tokens |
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

The schema is defined in `src/backend/main.py`. To add tables, update `DATABASE_SCHEMA` and `SCHEMA_COLUMNS`:

```python
DATABASE_SCHEMA = """
Tables:
- customers (customer_id, first_name, last_name, email, phone, created_at, country, city)
- orders (order_id, customer_id->customers, order_date, total_amount, status, shipping_address)
- your_new_table (id, column1, column2, foreign_key->other_table)
"""
```

---

## Debugging

### View AI Reasoning

Check `llm_calls.log` for detailed information:

```
Suggestions: ['c.customer_id = o.customer_id'] | Op: JOIN_CONDITION | Thought: orders.customer_id references customers.customer_id.
Selected suggestion: 'c.customer_id = o.customer_id'
```

### Common Issues

| Issue | Solution |
|-------|----------|
| No completions showing | Check VS Code settings for correct `pythonPath` and `scriptPath` |
| Slow completions | Reduce `LLM_MAX_TOKENS` or use faster model |
| Wrong suggestions | Review `llm_calls.log` to see AI reasoning |
| Python process timeout | Check network connectivity to LLM API |

---

## Development

### Project Structure

```
fast-sql/
├── src/
│   ├── extension.ts              # VS Code inline completion provider
│   └── backend/
│       ├── main.py               # Python AI backend (NDJSON loop)
│       ├── create_prompts.py     # Prompt construction
│       ├── utils.py              # SQL parsing utilities
│       └── __init__.py
├── tests/
│   ├── test_main.py              # Performance tests
│   ├── test_accuracy.py          # Accuracy tests
│   ├── test_nudging.py           # Multi-step interaction tests
│   └── __init__.py
├── package.json                  # Node.js config & extension manifest
├── tsconfig.json                 # TypeScript configuration
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment template
├── .gitignore
├── CLAUDE.md                     # Claude Code instructions
├── CONTRIBUTING.md               # Contribution guidelines
├── LICENSE                       # MIT License
└── README.md                     # This file
```

### Development Commands

```bash
# TypeScript
npm run compile          # Compile TypeScript
npm run watch            # Watch mode for development
npm run lint             # Lint TypeScript code

# Python
pytest                   # Run tests
pytest -v -s             # Verbose test output

# Build Extension
vsce package             # Package as .vsix file
```

### Adding Features

1. **New LLM Provider**: Update `src/backend/main.py` - modify client initialization
2. **New SQL Dialect**: Change `SQL_DIALECT` environment variable
3. **New Tables**: Update `DATABASE_SCHEMA` and `SCHEMA_COLUMNS` in `main.py`
4. **Custom Prompts**: Edit `construct_prompt()` in `src/backend/create_prompts.py`

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
