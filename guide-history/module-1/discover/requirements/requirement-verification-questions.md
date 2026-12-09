# Requirements Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini call fails (e.g., network error, rate limit, server busy), which errors should trigger a retry?

A) **Only HTTP 429 (rate limit) and 503 (service unavailable)** - these are the most common transient failures  
B) All exceptions from the Gemini client  
C) Only network-related errors (connection timeouts, DNS failures)  
D) Other (please describe)

**Recommended: A** - Target specific transient errors that typically resolve with a retry, avoiding wasted retries on permanent failures like authentication errors.

[Answer]:B) All exceptions from the Gemini client

---

## Question 2: Retry wait times
The rules specify `wait_exponential(multiplier=1, min=1, max=4)`. Should we follow this exactly?

A) **Yes, use exactly these parameters** - they provide 1s, 2s, 4s waits between attempts  
B) Use different wait times (please specify)  
C) Add random jitter to avoid thundering herd  
D) Other (please describe)

**Recommended: A** - The module rules specify these exact parameters, keeping it simple for learning.

[Answer]: A) **Yes, use exactly these parameters** - they provide 1s, 2s, 4s waits between attempts

---

## Question 3: Empty response handling
If Gemini returns a response with no text (empty string), should we:

A) **Return an empty string as the reply** - it's what Gemini sent, so report it truthfully  
B) Retry the call, treating it as a failure  
C) Return a default message like "No response available"  
D) Other (please describe)

**Recommended: A** - Return exactly what Gemini provides; the handler layer can decide how to present it to users.

[Answer]:A) **Return an empty string as the reply** - it's what Gemini sent, so report it truthfully

---

## Question 4: Duration tracking
The return dict includes "duration" (seconds the call took, including retries). Should this be:

A) **Wall-clock time from start of first attempt to end of successful attempt** - reflects the user's wait time  
B) Only the time of the successful API call  
C) Sum of all API call durations (excluding wait times between retries)  
D) Other (please describe)

**Recommended: A** - Total time matters for user experience and performance monitoring.

[Answer]:Yes: the total time, including the retries and waits, as the docstring says

---

## Question 5: Logging
Should `call_gemini()` log retry attempts or errors?

A) **Yes, log retry attempts at INFO level and final failure at ERROR** - helps with debugging and monitoring  
B) No logging - LangSmith tracing is enough  
C) Only log the final failure  
D) Other (please describe)

**Recommended: A** - The existing code uses Python logging extensively; following that pattern helps students understand production practices.

[Answer]:B) No logging - LangSmith tracing is enough - No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings.

---

## Question 6: Token count field names
The response's `usage_metadata` has `prompt_token_count`, `candidates_token_count`, `total_token_count`. Should the returned dict use:

A) **Different names: "input_tokens", "output_tokens", "total_tokens"** - matches LangSmith's expected field names  
B) The same names as Gemini's response  
C) Both sets of names (duplication)  
D) Other (please describe)

**Recommended: A** - The docstring specifies these field names, and they align with LangSmith conventions.

[Answer]:Map them: prompt_token_count to input_tokens, candidates_token_count to output_tokens, total_token_count to total_tokens, read from usage_metadata.

---

## Assumptions
1. The `@traceable` decorator is already configured correctly and doesn't need modification
2. The API key in `.env` is valid and has proper permissions
3. Network connectivity to Gemini's API is available
4. The tenacity library is already installed (listed in pyproject.toml)
5. Only the body of `call_gemini()` needs implementation; all imports and decorators stay as given
