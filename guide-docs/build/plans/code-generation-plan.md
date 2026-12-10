# Code Generation Plan: Module 3b

## guard.py

- [x] Import `re` module for regex pattern matching
- [x] Define the regex pattern `\b[Ee]\d{3,4}\b` to match staff IDs (E or e, followed by 3-4 digits, as whole words)
- [x] Use `re.findall()` to extract all staff IDs from the message text
- [x] Compare each found ID against the asker's ID using case-insensitive comparison (`.upper()`)
- [x] If any ID does not match the asker's ID, return a dict with `title` and `reason` keys containing a plain-language refusal message
- [x] If no other employee's ID is found, return `None`

## agent.py

### Imports and State Definition
- [x] Import `from langgraph.graph import StateGraph, END`
- [x] Import `from typing import TypedDict`
- [x] Import `from google.genai import types` for Content objects
- [x] Import `from mcp import ClientSession`
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `State` as a TypedDict with fields: `conversation` (list), `steps` (list), `ai_calls` (int), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `tool_results` (list), `reply` (str)

### model_step Node
- [x] Define `async def model_step(state: State)` that takes state and returns updated state
- [x] Get the list of available tools using `await list_tools(state["session"])`
- [x] Call the model using `await call_model(state["conversation"], tools)`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add the model's token counts to `state["input_tokens"]`, `state["output_tokens"]`, and `state["total_tokens"]`
- [x] Append the AI step using `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Append `result["content"]` to `state["conversation"]` (Gemini's own reply, not just the text)
- [x] If `result["text"]` is not empty, update `state["reply"]` with it
- [x] Store `result["tool_calls"]` in state for the routing edge to check
- [x] Return the updated state

### run_tools Node
- [x] Define `async def run_tools(state: State)` that takes state and returns updated state
- [x] Get the tool_calls from the last model response (stored in state)
- [x] For each tool call, call `await call_tool(state["session"], call.name, call.args, state["asker_id"])` and handle exceptions
- [x] Append a tool step using `tool_step(call.name, result_or_error, seconds)` to `state["steps"]` (this calls the helper from model_tools)
- [x] Collect each tool result as `{"name": call.name, "data": result_or_error}` in a list
- [x] Append all tool results to `state["tool_results"]`
- [x] Create the tool reply message using `tool_reply(calls_and_results)` and append it to `state["conversation"]`
- [x] Return the updated state

### Routing Edge
- [x] Define `def should_continue(state: State)` that returns `"tools"` or `END`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: if true, return `END`
- [x] Check if the last model response had tool_calls (from state): if none, return `END`
- [x] Otherwise return `"tools"` to call the tools

### Graph Construction
- [x] Create a `StateGraph` instance (no special typing needed, just pass State)
- [x] Add node `"model"` with `model_step` function
- [x] Add node `"tools"` with `run_tools` function
- [x] Set `"model"` as the entry point using `set_entry_point()`
- [x] Add conditional edge from `"model"` using `add_conditional_edges("model", should_continue)` with mapping `{"tools": "tools"}`
- [x] Add edge from `"tools"` back to `"model"` using `add_edge("tools", "model")`
- [x] Compile the graph using `.compile()`

### answer() Function
- [x] Store the `session` and `asker_id` in the initial state so nodes can access them
- [x] Initialize state with: conversation containing the user's message, empty steps list, zero counters, empty tool_results, empty reply
- [x] Invoke the graph with the initial state using `await graph.ainvoke(initial_state)`
- [x] Extract the final state from the result
- [x] Return a dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Verification Steps
- [x] Run `uv run pytest tests/test_module3b.py -v` and verify all 8 tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify it is refused with no AI or tool call
- [x] Run `uv run check.py` and verify all checks pass
