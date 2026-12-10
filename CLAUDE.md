# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Factory Inventory Management System Demo with GitHub integration - Full-stack application with Vue 3 frontend, Python FastAPI backend, and in-memory mock data (no database).

> ⚠️ **This repository and any fork you create are PUBLIC.** Do not commit credentials, internal hostnames, or private registry URLs. `client/.npmrc` pins the public npm registry and `client/package-lock.json` is gitignored to prevent locally-configured registries from leaking into commits — leave both in place.

## Critical Tool Usage Rules

### Subagents
Use the Task tool with these specialized subagents for appropriate tasks:

- **vue-expert**: Use for Vue 3 frontend features, UI components, styling, and client-side functionality
  - Examples: Creating components, fixing reactivity issues, performance optimization, complex state management
  - **MANDATORY RULE: ANY time you need to create or significantly modify a .vue file, you MUST delegate to vue-expert**
- **code-reviewer**: Use after writing significant code to review quality and best practices
- **debugger**: Use to investigate runtime errors, failed requests, console errors, or test tracebacks; it finds the root cause and suggests a fix but does not edit files
- **Explore**: Use for understanding codebase structure, searching for patterns, or answering questions about how components work
- **general-purpose**: Use for complex multi-step tasks or when other agents don't fit

### Skills
- **backend-api-test** skill: Use when writing or modifying tests in `tests/backend` directory with pytest and FastAPI TestClient

### MCP Tools
- **ALWAYS use GitHub MCP tools** (`mcp__github__*`) for ALL GitHub operations
  - Exception: Local branches only - use `git checkout -b` instead of `mcp__github__create_branch`
- **ALWAYS use Playwright MCP tools** (`mcp__playwright__*`) for browser testing
  - Test against: `http://localhost:3000` (frontend), `http://localhost:8001` (API)

## Stack
- **Frontend**: Vue 3 + Composition API + Vite (port 3000)
- **Backend**: Python FastAPI (port 8001)
- **Data**: JSON files in `server/data/` loaded via `server/mock_data.py`

## Commands

```bash
# Both servers at once (macOS/Linux); stop with ./scripts/stop.sh
./scripts/start.sh

# Backend (http://localhost:8001, docs at /docs)
cd server && uv sync && uv run python main.py
# Without uv: pip install -r server/requirements.txt && python3 server/main.py

# Frontend (http://localhost:3000)
cd client && npm install && npm run dev
cd client && npm run build      # production build -> client/dist/

# Backend tests (pytest config lives in tests/pytest.ini; testpaths = backend)
cd tests && uv run --project ../server pytest
cd tests && uv run --project ../server pytest backend/test_inventory.py::TestInventoryEndpoints::test_name
```

pytest, httpx, and pytest-asyncio are uv dev-dependencies in `server/pyproject.toml` only; they are not in `server/requirements.txt`. There is no linter, and there are no frontend tests.

## Architecture

**Data flow**: `useFilters()` state → view calls `client/src/api.js` → FastAPI query params → in-memory filtering in `server/main.py` → Pydantic `response_model` → view computed properties.

- **Backend data**: `server/mock_data.py` loads every `server/data/*.json` once at import time into module-level lists. There is no persistence, so any mutation lasts only until the process restarts. `server/generate_data.py` regenerates the JSON.
- **Server-side filtering**: Every filtered endpoint goes through two helpers in `main.py`. `apply_filters()` handles warehouse (exact match) and category/status (case-insensitive). `filter_by_month()` handles `month`, a substring match on `order_date`, either `YYYY-MM` or a quarter key such as `Q3-2025`. The quarter keys are hard-coded for 2025 in `QUARTER_MAP`. A value of `'all'` (or no value) skips the filter, and `api.js` leaves `'all'` out of the query string.
- **Filter state**: `client/src/composables/useFilters.js` keeps its refs at module scope, so every component shares one filter state (a singleton). `getCurrentFilters()` maps the UI's "period" filter to the API's `month` param.
- **i18n / currency**: `composables/useI18n.js` (en/ja locales in `client/src/locales/`, saved to localStorage under `app-locale`) and `utils/currency.js` (USD/JPY formatting and conversion). User-visible strings should go through the locale files.
- **Routing**: `client/src/main.js` sets up the routes `/`, `/inventory`, `/orders`, `/demand`, `/spending`, and `/reports`. `views/Backlog.vue` exists but has no route.
- `server/CLAUDE.md` and `client/CLAUDE.md` hold more detailed backend and frontend conventions.

## API Endpoints
- `GET /api/inventory`, `/api/inventory/{id}` - Filters: warehouse, category
- `GET /api/orders`, `/api/orders/{id}` - Filters: warehouse, category, status, month
- `GET /api/dashboard/summary` - All filters (`total_backlog_items` ignores them)
- `GET /api/demand`, `/api/backlog` - No filters (backlog adds a computed `has_purchase_order` flag)
- `GET /api/spending/*` - summary, monthly, categories, transactions
- `GET /api/reports/quarterly`, `/api/reports/monthly-trends`
- `api.js` calls `POST /api/purchase-orders` and `GET /api/purchase-orders/{backlog_item_id}`, but the backend does not implement either yet (the `CreatePurchaseOrderRequest` model exists).

## Code Conventions
- Always document non-obvious logic changes with comments

## Common Issues
1. Use unique keys in v-for (not `index`) - use `sku`, `month`, etc.
2. Validate dates before `.getMonth()` calls
3. Update Pydantic models when changing JSON data structure
4. Inventory filters don't support month (no time dimension)
5. Revenue goals: $800K/month single, $9.6M YTD all months

## File Locations
- Views: `client/src/views/*.vue`
- API Client: `client/src/api.js`
- Backend: `server/main.py`, `server/mock_data.py`
- Data: `server/data/*.json`
- Styles: `client/src/App.vue`

## Design System
- Colors: Slate/gray (#0f172a, #64748b, #e2e8f0)
- Status: green/blue/yellow/red
- Charts: Custom SVG, CSS Grid for layouts
- No emojis in UI
