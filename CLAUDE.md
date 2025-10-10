# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SQL Intelligent Autocomplete is a VS Code extension that provides AI-powered, schema-aware SQL autocompletion. It uses a hybrid architecture:
- **Frontend**: TypeScript VS Code extension (`src/extension.ts`)
- **Backend**: Python AI service (`src/backend/main.py`) that processes completion requests using LLMs

The extension intercepts SQL typing events, sends context to the Python backend via stdin/stdout, and displays AI-generated suggestions in the editor.

## Architecture

### Communication Flow
1. User types in a `.sql` file in VS Code
2. TypeScript extension captures text up to cursor position
3. Extension spawns Python process and sends JSON via stdin: `{"textUpToCursor": "...", "fullText": "...", "cursorOffset": ...}`
4. Python backend constructs a prompt with database schema and partial query
5. LLM generates structured JSON response with reasoning and suggestions
6. Python extracts best suggestion and returns to stdout
7. TypeScript creates CompletionItem and displays in VS Code

### Key Components
- **src/backend/main.py**: Core AI backend with LLM integration, structured JSON prompting, and extensive logging
- **src/extension.ts**: VS Code completion provider with debouncing and progress indicators
- **tests/**: Comprehensive test suites for performance, accuracy, and integration testing
- **DATABASE_SCHEMA** (in src/backend/main.py): Hardcoded schema for customers, orders, products, and order_items tables
- **llm_calls.log**: Debug log capturing all LLM interactions with reasoning analysis

## Development Commands

### Setup
```bash
# Install Node.js dependencies
npm install

# Install Python dependencies
pip install -r requirements.txt

# Create .env file with:
# LLM_API_KEY=your_api_key
# LLM_API_BASE_URL=https://api.groq.com/openai/v1
# LLM_MODEL_NAME=llama3-8b-8192
# SQL_DIALECT=Trino
```

### Build and Development
```bash
# Compile TypeScript
npm run compile

# Watch mode for development
npm run watch

# Lint TypeScript code
npm run lint
```

### Testing
```bash
# Run all tests
pytest

# Run specific test suites
pytest tests/test_main.py           # Basic performance tests
pytest tests/test_accuracy.py       # Accuracy validation tests
pytest tests/test_nudging.py        # Multi-step user interaction tests

# Run with verbose output
pytest -v -s
```

## Configuration

### VS Code Extension Settings
The extension requires two settings in VS Code (`sql-ai.*`):
- `sql-ai.pythonPath`: Full path to Python executable (e.g., `.venv/Scripts/python.exe`)
- `sql-ai.scriptPath`: Full path to `src/backend/main.py`

### Environment Variables (Python Backend)
All configuration is in `src/backend/main.py` CONFIG dictionary:
- `LLM_API_KEY`: Required API key for LLM provider
- `LLM_API_BASE_URL`: API endpoint (default: Groq)
- `LLM_MODEL_NAME`: Model to use (default: llama3-8b-8192)
- `SQL_DIALECT`: SQL dialect for prompts (default: Trino)
- `LLM_MAX_TOKENS`: Max completion tokens (default: 50)
- `LLM_TEMPERATURE`: LLM temperature (default: 0.1)

## Important Design Patterns

### Structured JSON Responses
The Python backend uses a sophisticated prompting strategy that requests structured JSON from the LLM:
```json
{
  "thought_process": "Step-by-step reasoning",
  "identified_operation": "Operation type",
  "tables_considered": ["relevant", "tables"],
  "suggestions": ["completion1", "completion2"]
}
```

This enables detailed debugging through `llm_calls.log` which logs the AI's reasoning process.

### Completion Text Handling
**Critical**: The LLM returns FULL completed words, not suffixes. The extension uses `wordRange` to replace the entire word being typed, not append to it. This prevents issues like "custcustomer_id" when completing "cust".

### Performance Optimizations
- **Debouncing**: 300ms delay in TypeScript to avoid excessive API calls
- **Input filtering**: Skips requests for very short (<2 chars) or very long (>1000 chars) inputs
- **Timeout**: 20-second kill timeout for Python processes
- **Max tokens**: Limited to prevent expensive/slow completions

## Testing Philosophy

The test suites validate three dimensions:
1. **Performance** (`tests/test_main.py`): Ensures completions return within 3 seconds
2. **Accuracy** (`tests/test_accuracy.py`): Validates suggestions match expected schema elements
3. **Context awareness** (`tests/test_nudging.py`): Tests multi-step scenarios where users "nudge" the AI with more context

All tests use the same `generate_completion()` function that the live extension uses.

## Database Schema

The system operates on a hardcoded e-commerce schema:
- **customers**: customer_id (PK), first_name, last_name, email, phone, created_at, country, city
- **orders**: order_id (PK), customer_id (FK→customers), order_date, total_amount, status, shipping_address
- **products**: product_id (PK), product_name, category, price, stock_quantity, supplier
- **order_items**: order_item_id (PK), order_id (FK→orders), product_id (FK→products), quantity, unit_price

Foreign key relationships are documented in the schema string as `column→table`.

## Debugging

### View LLM Reasoning
Check `llm_calls.log` for detailed information about every completion request:
- Raw prompts sent to LLM
- Complete JSON responses
- AI's thought process and identified operation
- Tables considered and all suggestions
- Performance metrics

### Common Issues
- **No completions showing**: Check VS Code settings for correct pythonPath and scriptPath
- **Slow completions**: Check LLM_MAX_TOKENS and consider using faster model
- **Wrong suggestions**: Review llm_calls.log to see AI's reasoning; may need prompt tuning
- **"Python process timed out"**: Increase timeout in extension.ts or optimize prompt/model

## Extension Points

To modify the system:
- **Add new tables**: Update DATABASE_SCHEMA string in src/backend/main.py
- **Change LLM provider**: Update LLM_API_BASE_URL and client initialization in src/backend/main.py
- **Modify prompting**: Edit construct_prompt() function in src/backend/main.py
- **Add more languages**: Update package.json contributes.languages section
- **Customize completion UI**: Modify CompletionItem creation in src/extension.ts

## Project Structure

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
├── package.json               # Node.js dependencies
├── tsconfig.json              # TypeScript configuration
├── requirements.txt           # Python dependencies
├── .gitignore
├── .env.example               # Environment template
├── CLAUDE.md                  # This file
├── CONTRIBUTING.md            # Contribution guidelines
├── LICENSE                    # MIT License
└── README.md                  # Main documentation
```
