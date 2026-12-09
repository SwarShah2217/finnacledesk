# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
**What changes:** Replace the `NotImplementedError` in the `call_gemini()` function body with the implementation.

**What stays the same:**
- All imports at the top
- `MODEL_NAME = "gemini-3.5-flash-lite"`
- `GeminiAPIError` class definition
- The `@traceable` decorator line above `call_gemini()`
- The function signature: `def call_gemini(message_text: str, system_instruction: str) -> dict:`
- The docstring

**What gets added:**
- A helper function with `@retry` decorator to handle the Gemini API call with automatic retries
- Logic to track start time for duration measurement
- Create the Gemini client with the API key from environment
- Call `client.models.generate_content()` with the specified parameters
- Extract the reply text from the response
- Extract the three token counts from `usage_metadata`
- Calculate total duration
- Return a dict with `reply`, `usage_metadata`, and `duration` fields
- Error handling to raise `GeminiAPIError` after 3 failed attempts

## Tests to Run

### Unit tests (fake Gemini client)
**Command:** `uv run pytest tests/test_module1.py`

**Tests that will pass:**
1. `test_it_returns_the_answer` - verifies reply field contains response text
2. `test_it_returns_the_real_token_counts` - verifies usage_metadata has correct field names and values
3. `test_it_sends_the_question_and_the_instruction` - verifies correct model, message, and system instruction
4. `test_it_reports_how_long_the_call_took` - verifies duration is a number >= 0
5. `test_a_failure_is_retried` - verifies retry on first failure
6. `test_it_gives_up_after_three_attempts` - verifies exactly 3 attempts before raising error
7. `test_live_gemini_answers` - SKIPPED (requires RUN_LIVE=1)

### CLI test (real Gemini API)
**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Expected:** JSON response with reply text and usage showing token counts > 0

### Full system check
**Command:** `uv run check.py`

**Expected:** All 7 checks pass

## What We Will NOT Do

- Change any other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`)
- Add logging statements inside `call_gemini()` (LangSmith tracing is already configured)
- Modify the `@traceable` decorator or its parameters
- Change the function signature or return type
- Add conversation history support (that's Module 3)
- Add image handling
- Support multiple models or streaming responses
- Change the retry parameters from what the rules specify
- Write the API key into any file or print it to logs

## Order of Work

1. Write the implementation in `gemini_client.py`
2. Run `uv run pytest tests/test_module1.py` and verify all 6 tests pass
3. Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify real Gemini response
4. Run `uv run check.py` and verify 7/7 pass
5. Report results with quoted output
