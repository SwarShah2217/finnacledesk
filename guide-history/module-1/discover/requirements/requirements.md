# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a user's question to Google's Gemini API, handle transient failures with automatic retry, and return the AI's answer with accurate token counts for cost tracking.

## Functional Requirements

### FR1: Call Gemini API
Call Google Gemini using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with:
- `model=MODEL_NAME` (gemini-3.5-flash-lite)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct model, message text, and system instruction are sent.

### FR2: Extract reply text
Read the response's `.text` property and return it in the dict's `"reply"` field. If Gemini returns an empty string, return that empty string (not a placeholder or error message).

**Test:** `test_it_returns_the_answer` checks that the reply field contains Gemini's text.

### FR3: Extract real token counts
Read three counts from the response's `usage_metadata`:
- `prompt_token_count` → return as `"input_tokens"`
- `candidates_token_count` → return as `"output_tokens"`
- `total_token_count` → return as `"total_tokens"`

Never estimate or invent these numbers; LangSmith calculates cost from them.

**Test:** `test_it_returns_the_real_token_counts` checks that the usage_metadata dict has all three fields with the exact values Gemini reported.

### FR4: Retry transient failures
If the Gemini call raises any exception, retry up to 3 attempts total, waiting exponentially longer between attempts using tenacity's `@retry` decorator with:
- `stop=stop_after_attempt(3)` (try at most 3 times)
- `wait=wait_exponential(multiplier=1, min=1, max=4)` (wait 1s, 2s, 4s)

After 3 failures, raise `GeminiAPIError` with a brief message (e.g., "Gemini API unavailable after 3 attempts").

**Test:** `test_a_failure_is_retried` verifies a single failure triggers one retry, and `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before raising GeminiAPIError.

### FR5: Track total duration
Measure wall-clock time from the start of the first attempt to the end of the successful attempt (including all retry waits), and return it in seconds as the `"duration"` field.

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

## Guardrails

### G1: API key security
The API key is read only from the `.env` file via `os.getenv("GEMINI_API_KEY")`. The key must never be:
- Printed to console or logs
- Written to any file (code, config, or documentation)
- Included in git commits

**Enforcement:** The key is read once at call time. No logging is added to `call_gemini()` (the `@traceable` decorator already records metadata). At Finish stage, the key check (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`) must find nothing.

### G2: Preserve tracing
The `@traceable` decorator above `call_gemini()` must remain unchanged. It sends each call's metadata (model, tokens, cost) to LangSmith for observability.

**Enforcement:** The implementation only modifies the function body, not the decorator or function signature.

### G3: Accurate token counts
Token counts must come directly from Gemini's `usage_metadata`, never estimated, cached, or invented. This ensures LangSmith's cost calculations are correct.

**Enforcement:** `test_it_returns_the_real_token_counts` verifies the returned counts match the response object's values exactly.

## Out of Scope
- Conversation history (Module 3)
- Image attachments (future module)
- Streaming responses
- Multiple model support
- Custom retry strategies beyond the specified parameters

## Success Criteria

The implementation is complete when all three verification checks pass:

### SC1: Unit tests pass
**Command:** `uv run pytest tests/test_module1.py`

**Current state:** 6 failed, 1 skipped (live test requires RUN_LIVE=1)
- `test_it_returns_the_answer` - FAIL (NotImplementedError)
- `test_it_returns_the_real_token_counts` - FAIL (NotImplementedError)
- `test_it_sends_the_question_and_the_instruction` - FAIL (NotImplementedError)
- `test_it_reports_how_long_the_call_took` - FAIL (NotImplementedError)
- `test_a_failure_is_retried` - FAIL (NotImplementedError)
- `test_it_gives_up_after_three_attempts` - FAIL (NotImplementedError)
- `test_live_gemini_answers` - SKIPPED

**Expected:** All 6 tests pass, 1 skipped. Summary line must show "6 passed, 1 skipped".

### SC2: CLI works with real Gemini API
**Command:** `uv run ask.py "What is FinnacleDesk?" --as E012`

**Current state:** Returns error response with "Internal error" because call_gemini() is not implemented.

**Expected:** 
- Returns valid JSON with `"reply"` containing Gemini's answer (not an error message)
- Response includes `"usage"` field with token counts (all three values > 0)
- No exceptions or tracebacks in output

### SC3: Full system check passes
**Command:** `uv run check.py`

**Current state:** 5/7 checks pass
- PASS: All .env settings have values
- PASS: GET / returns the chat page
- PASS: GET /api/employees returns staff list
- FAIL: POST /api/chat response missing 'usage'
- FAIL: Gemini test call failed
- PASS: LangSmith tracing is configured
- PASS: handle() returns a reply

**Expected:** All 7 checks pass. Summary line must show "7/7 checks passed".
