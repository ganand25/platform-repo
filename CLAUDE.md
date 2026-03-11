# Platform Service Documentation

## Architecture

This is a Python FastAPI platform service with feature flag support for B2B functionality.

### Structure

```
platform-repo/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application with endpoints
│   ├── feature_flags.py     # Feature flag management
│   ├── db.py                # In-memory database
│   └── services/
│       ├── __init__.py
│       ├── user_service.py  # User management
│       └── wallet_service.py # Wallet and transaction management
├── tests/
│   ├── __init__.py
│   └── test_platform.py     # Comprehensive test suite
├── requirements.txt
└── CLAUDE.md
```

## Core Components

### Feature Flags (`app/feature_flags.py`)

Feature flags control business feature availability per business_id.

**Current flags for `b2b_corp`:**
- `ff_b2b_enhanced_user`: Enables enhanced user fields (type, company_name, role, department, business_tier)
- `ff_b2b_bulk_charge`: Enables business expense categorization (category, tax_deductible, invoice_eligible)
- `ff_b2b_detailed_balance`: Enables detailed balance breakdown with category totals and transaction count

### Database (`app/db.py`)

In-memory storage with three collections:
- `users`: User records indexed by user_id
- `wallets`: Wallet records indexed by user_id
- `transactions`: Transaction records indexed by transaction_id

**Important:** Call `db.reset()` before each test to ensure clean state.

### Services

#### User Service (`app/services/user_service.py`)

- `create_user(name, email, business_id)`: Creates user with auto-generated ID and wallet
  - With `ff_b2b_enhanced_user`: Returns business user type with additional fields
  - Without flag: Returns standard user type
- `get_user(user_id)`: Retrieves user by ID

#### Wallet Service (`app/services/wallet_service.py`)

- `charge_wallet(user_id, amount, description, business_id)`: Creates transaction and updates balance
  - With `ff_b2b_bulk_charge`: Adds business expense categorization
  - Without flag: Uses general category
- `get_balance(user_id, business_id)`: Returns wallet balance
  - With `ff_b2b_detailed_balance`: Includes breakdown by category and transaction count
  - Without flag: Returns simple balance only

### API Endpoints (`app/main.py`)

All endpoints return standardized response:
```json
{
  "success": bool,
  "data": dict | null,
  "error": str | null
}
```

**Endpoints:**
- `GET /health`: Health check (200)
- `POST /users`: Create user (201)
- `GET /users/{user_id}`: Get user (200/404)
- `POST /wallet/charge`: Charge wallet (201/404)
- `GET /wallet/{user_id}/balance?business_id={id}`: Get balance (200/404)

## Conventions

### Feature Flag Rules

**CRITICAL:** All new business features MUST be behind feature flags.

**Naming convention:** `ff_{business}_{feature}`
- `ff_` prefix required
- Business segment identifier (e.g., `b2b`, `enterprise`)
- Feature name in snake_case

**Examples:**
- `ff_b2b_enhanced_user`
- `ff_b2b_bulk_charge`
- `ff_enterprise_priority_support`

### Code Standards

1. **Feature flag checks:** Always pass `business_id` to feature flag checks
2. **Error handling:** Raise `ValueError` for business logic errors, let FastAPI handle HTTP errors
3. **Database:** Use global counters for ID generation
4. **Type hints:** Use Python type hints for function signatures
5. **Docstrings:** Include concise docstrings for all public functions

### Test Patterns

Tests MUST cover both flag-enabled and flag-disabled scenarios:

```python
def test_feature_with_flag_on():
    # Use business_id that has flag enabled (e.g., "b2b_corp")
    # Assert enhanced behavior

def test_feature_with_flag_off():
    # Use business_id without flag (e.g., "other_business")
    # Assert default behavior
```

**Test structure:**
- Use `@pytest.fixture(autouse=True)` to reset DB before each test
- Use FastAPI `TestClient` for endpoint testing
- Group tests by endpoint in classes
- Test both success and error cases

## Running the Service

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Tests

```bash
pytest tests/ -v
```

### Run Development Server

```bash
uvicorn app.main:app --reload
```

Server runs at http://localhost:8000

### API Documentation

FastAPI auto-generates docs at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Development Workflow

1. **Adding new features:**
   - Create feature flag in `feature_flags.py`
   - Implement feature in appropriate service
   - Add conditional logic based on flag
   - Write tests for flag-on AND flag-off scenarios

2. **Testing changes:**
   - Always run full test suite before committing
   - Ensure DB reset happens between tests
   - Verify both enabled and disabled flag paths

3. **Committing:**
   - Run `pytest` to verify all tests pass
   - Use conventional commit messages
   - Include test coverage for new features
