# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Define an internal function `_make_call()` that takes `message_text` and `system_instruction` as parameters
- [x] Add the `@retry` decorator with `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)`
- [x] Inside the helper, create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object from the helper function

**Why:** Separating the API call into its own function with the `@retry` decorator keeps the retry logic clean and testable. The decorator automatically handles the wait times and retry attempts.

### Step 2: Track timing in the main function
- [x] At the start of `call_gemini()`, record the start time: `start_time = time.time()`
- [x] This captures when the first attempt begins

**Why:** We need wall-clock time including all retry waits, so we measure from the very beginning.

### Step 3: Call the helper with error handling
- [x] Wrap the call to `_make_call()` in a try-except block
- [x] In the try block, call `response = _make_call(message_text, system_instruction)`
- [x] In the except block, catch all exceptions and raise `GeminiAPIError` with a message like "Gemini API unavailable after 3 attempts"

**Why:** After tenacity exhausts all 3 attempts, it will raise the last exception. We catch that and convert it to our custom `GeminiAPIError` that the handler knows how to present to users.

### Step 4: Extract the reply text
- [x] Get the reply text: `reply_text = response.text`
- [x] Handle the case where `response.text` might be None by using: `reply_text = response.text if response.text else ""`

**Why:** Gemini might return an empty response in some cases. We return an empty string rather than None to match the return type specification.

### Step 5: Extract token counts
- [x] Get the usage metadata object: `usage = response.usage_metadata`
- [x] Read the three counts: `input_tokens = usage.prompt_token_count`, `output_tokens = usage.candidates_token_count`, `total_tokens = usage.total_token_count`
- [x] Create the usage_metadata dict: `usage_metadata = {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`

**Why:** LangSmith expects specific field names (input_tokens, output_tokens, total_tokens) which differ from Gemini's field names, so we map them here.

### Step 6: Calculate duration and return
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the complete dict: `return {"reply": reply_text, "usage_metadata": usage_metadata, "duration": duration}`

**Why:** This gives the caller everything they need: the answer, accurate token counts for cost tracking, and timing for performance monitoring.

## Verification Checklist

After implementing all steps:
- [x] The `@traceable` decorator line is unchanged
- [x] The function signature is unchanged
- [x] No logging statements were added
- [x] The API key is only read via `os.getenv()`, never printed
- [x] All imports at the top remain unchanged
- [x] Run `uv run pytest tests/test_module1.py` - expect 6 passed, 1 skipped
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012` - expect real response with token counts
- [x] Run `uv run check.py` - expect 7/7 checks passed
