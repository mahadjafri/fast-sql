# CLAUDE.md

This file provides guidance to Claude Code when working with code in this repository.

## Project Overview

Fast-SQL is a VS Code extension that provides AI-powered, schema-aware SQL autocompletion. Hybrid architecture:
- **Frontend**: TypeScript VS Code extension (`src/extension.ts`) — registers an `InlineCompletionItemProvider`
- **Backend**: Python AI service (`src/backend/main.py`) — persistent NDJSON loop process

See `README.md` for full architecture documentation.

## Key Components

| File | Purpose |
|------|---------|
| `src/extension.ts` | Spawns Python backend once at activation, sends NDJSON requests, displays inline ghost text |
| `src/backend/main.py` | Persistent `for line in sys.stdin` loop; calls LLM; validates suggestions against schema |
| `src/backend/create_prompts.py` | `construct_prompt()` — builds the LLM prompt with schema, parsed context, few-shot examples |
| `src/backend/utils.py` | `parse_table_bindings()`, `detect_unresolved_alias_prefix()` — SQL alias parsing |

## Development Commands

```bash
# Setup
npm install
pip install -r requirements.txt
cp .env.example .env  # then fill in LLM_API_KEY

# Build
npm run compile
npm run watch

# Test
pytest
pytest tests/test_accuracy.py -v -s
```

## Configuration

### VS Code Settings (`sql-ai.*`)
- `sql-ai.pythonPath`: Full path to Python executable (e.g., `.venv/Scripts/python.exe`)
- `sql-ai.scriptPath`: Full path to `src/backend/main.py`

### Environment Variables
- `LLM_API_KEY`: Required
- `LLM_API_BASE_URL`: Default `https://api.groq.com/openai/v1`
- `LLM_MODEL_NAME`: Default `llama3-8b-8192`
- `SQL_DIALECT`: Default `Trino`
- `LLM_MAX_TOKENS`: Default `100` (effective 300 after 3x multiplier)
- `LLM_TEMPERATURE`: Default `0.1`

## Important Design Patterns

### Persistent NDJSON Process
The Python backend runs as a long-lived process. The TypeScript extension writes one JSON line per request to stdin (with a `requestId`) and reads the matching response from stdout. Do NOT revert to spawning a new process per request.

### Inline Completions (not dropdown)
Uses `vscode.languages.registerInlineCompletionItemProvider`. Returns `vscode.InlineCompletionItem[]`. Do NOT use `CompletionItemProvider` or `CompletionItem`.

### Structured JSON Responses
The LLM returns a JSON object with `thought_process`, `identified_operation`, `tables_considered`, and `suggestions`. Only `suggestions[0]` is used, after schema validation.

### Schema Validation
`_suggestion_is_valid()` in `main.py` checks identifiers in the suggestion against `SCHEMA_COLUMNS` and `ALL_TABLES`. If invalid, the next suggestion in the list is tried.

### Pre-parsed SQL Context
`parse_table_bindings()` and `detect_unresolved_alias_prefix()` from `utils.py` are called in `generate_completion()` before the LLM call. Their output is injected into the prompt as a `### PARSED CONTEXT` section in `create_prompts.py`.

### Completion Text Handling
The LLM returns full completed identifiers. The extension uses `wordRange.start` to replace the partial word being typed, not append to it.

## Database Schema

```
customers    (customer_id PK, first_name, last_name, email, phone, created_at, country, city)
orders       (order_id PK, customer_id FK->customers, order_date, total_amount, status, shipping_address)
products     (product_id PK, product_name, category, price, stock_quantity, supplier)
order_items  (order_item_id PK, order_id FK->orders, product_id FK->products, quantity, unit_price)
```

To add tables: update `DATABASE_SCHEMA` string and `SCHEMA_COLUMNS` dict in `main.py`.

## Extension Points

- **Add tables**: Update `DATABASE_SCHEMA` + `SCHEMA_COLUMNS` in `src/backend/main.py`
- **Change LLM provider**: Update `LLM_API_BASE_URL` and client init in `main.py`
- **Modify prompting**: Edit `construct_prompt()` in `src/backend/create_prompts.py`
- **Add SQL languages**: Update `package.json` contributes.languages
