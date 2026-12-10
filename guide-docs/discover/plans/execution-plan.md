# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex pattern to find staff IDs: `\b[Ee]\d{3,4}\b` (the letter E or e, followed by 3 or 4 digits, as a whole word)
- Extract all staff IDs from the text using `re.findall()`
- Compare each found ID against the asker's ID (case-insensitive comparison)
- If any ID does not match the asker's ID, return `{"title": "...", "reason": "..."}` with a plain-language message
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Import LangGraph: `from langgraph.graph import StateGraph, END`
- Import typing for state: `from typing import TypedDict, Annotated`
- Define a `State` TypedDict with fields: `conversation` (list of Content), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `reply` (str)
- Define `model_step(state)`: calls `list_tools()`, then `call_model()`, increments `ai_calls`, updates token counters, appends the AI step, appends the model's Content to conversation, and updates `reply` if the model returned text
- Define `tool_step(state)`: iterates over tool_calls from the last model reply, calls each tool with `call_tool()`, appends each tool step, collects tool results, and appends the tool_reply Content to conversation
- Define `should_continue(state)`: returns END if `ai_calls >= MAX_AI_CALLS` or if the last model call had no tool_calls; otherwise returns "tools"
- Build the StateGraph: add nodes for model_step and tool_step, set model_step as the entry point, add a conditional edge from model_step to should_continue, add an edge from tool_step back to model_step
- Initialize state with the user's message in conversation
- Compile and invoke the graph
- Return the final state as a dict with the required fields

## Tests to Run

1. `uv run pytest tests/test_module3b.py -v` - All 8 tests in the locked test file
2. `uv run ask.py "What is my meal limit?" --as E012` - Should cite FIN-001 from handbook
3. `uv run ask.py "What is the status of my last claim?" --as E017` - Should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - Should be refused with no AI or tool call
5. `uv run check.py` - Project-wide checks (no prints to stdout, no hardcoded keys, etc.)

## What We Will Not Do

- Build conversation memory across multiple messages (each message starts fresh)
- Add a YAML allow-list of which employees may ask about which others
- Implement questions back to the user when information is missing
- Add logging or tracing beyond what the given helpers already provide
- Change any of the given files (`handler.py`, `model_tools.py`, `mcp_runtime.py`, `tests/test_module3b.py`)
- Create additional test files (tests are sufficient; the student may add their own if they wish)
