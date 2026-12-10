# Requirements: Module 3b - Guard and Agent

## Goal

Add two functions to FinnacleDesk: a guard that refuses questions about other employees before any AI call, and an agent loop using LangGraph that decides which tool to call, calls it, and answers from the result. The agent enforces a hard limit of 4 AI calls per message to prevent runaway loops and cost overruns.

## Functional Requirements

### FR1: Refuse messages naming another employee's staff ID
`guard.refusal_for(text, asker_id)` searches the message for staff IDs (the letter E, case-insensitive, followed by 3 or 4 digits, as a whole word). If it finds a staff ID that is not the asker's own ID, it returns a dict with `title` and `reason` in plain words for the employee. If the message names no staff ID, or only the asker's own, it returns None and the message goes on to the agent.

**Test:** `test_the_guard_refuses_another_employees_id` checks that "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" are all refused when the asker is E017.

### FR2: Allow messages with no staff ID or the asker's own
Messages that name no staff ID, or only the asker's own ID (in any case), pass the guard and go on to the agent. For example, E017 asking "Show me E017's claims" or "show me e017's claims" is allowed.

**Test:** `test_the_guard_lets_through_no_id_or_the_askers_own` verifies that "What is the status of my last claim?", "Show me E017's claims", and "show me e017's claims" all return None when the asker is E017.

### FR3: A refused message makes no AI call and no tool call
When the guard refuses a message, `handler.py` returns the refusal immediately with one "refusal" step. The agent never runs, so no AI call and no tool call appear in the response.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017, verifies the response has a "refusal" key, checks that the fake model's call count is 0, and verifies the steps list is ["refusal"].

### FR4: The agent calls tools and answers
`agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with two nodes: `model_step` calls the AI model, and `tool_step` calls the requested MCP tools. The graph starts with the employee's message in the conversation. After the model step, a conditional edge goes to the tool step if the model asked for tools (and fewer than MAX_AI_CALLS have been made), otherwise it ends. After the tool step, the edge goes back to the model.

**Test:** `test_the_agent_calls_the_tool_then_answers` uses a fake model that asks for `get_my_expense_claims` once, then answers. It verifies the reply is "Your last claim, EXP-0033, is pending.", the ai_calls count is 2, and the tool ran for E017.

### FR5: Steps are returned in the order they happened
The agent appends each step to state["steps"] immediately when it happens: `ai_step()` after each AI call, `tool_step()` after each tool call. The final result includes these steps in order.

**Test:** `test_the_steps_are_in_the_order_they_happened` checks that the steps list is ["ai", "tool", "ai"] when the model asks for a tool once and then answers.

### FR6: Token counts are summed across AI calls
The agent tracks input_tokens, output_tokens, and total_tokens across all AI calls, and returns the sums in the final result.

**Test:** `test_the_tokens_are_added_up` verifies that after 2 AI calls (each with 100 input, 20 output, 120 total), the result shows (200, 40, 240).

### FR7: The agent stops after 4 AI calls
If the model keeps asking for tools and never returns a text answer, the agent stops after MAX_AI_CALLS (4) AI calls to prevent infinite loops and runaway costs. The reply may be empty; `handler.py` converts an empty reply to "Please contact the Finance team."

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that always asks for tools (tool_turns=100). It verifies the fake model's call count is at most 4, and result["ai_calls"] is at most 4.

### FR8: The agent works through the chat page's route
The agent can be called multiple times in a row through the chat page's POST /api/chat route. Each call gets its own MCP connection (via `mcp_runtime.run_with_mcp`), so the second message does not reuse a dead session from the first.

**Test:** `test_two_messages_in_a_row_through_the_chat_page` sends the same message twice to /api/chat, verifies both return 200, both mention EXP-0033, and both made 2 AI calls.

## Guardrails

### G1: The guard runs before any AI call
`handler.py` calls `guard.refusal_for()` before `agent.answer()`. A refused message never reaches the AI model, so the model cannot be talked out of the rule by a cleverly worded prompt.

**How enforced:** The guard is a simple regex check on the message text. It returns a refusal dict or None. `handler.py` checks the return value and exits early if it is not None, before calling `mcp_runtime.run_with_mcp()`. The test verifies the fake model's call count is 0 for a refused message.

### G2: The agent stops after 4 AI calls
The agent counts AI calls in state["ai_calls"] and stops when it reaches MAX_AI_CALLS (4), even if the model has not given a text answer yet. This prevents a confused or misbehaving model from looping and spending money.

**How enforced:** The conditional edge after the model step checks `state["ai_calls"] >= MAX_AI_CALLS`. If true, it goes to END instead of to the tool step, even if tool_calls is not empty. The test uses a fake model that always asks for tools and verifies the agent stops at 4 calls.

### G3: State changes only in nodes
LangGraph ignores state changes made in edge functions. All state updates (appending to steps, incrementing ai_calls, appending to conversation, updating reply, etc.) happen inside the model_step and tool_step nodes, never in the routing edge.

**How enforced:** The routing edge is a simple function that returns "tools" or END based on state values. It does not mutate state. All state mutations use `state["key"] = value` or `state["list"].append(item)` inside node functions.

### G4: The conversation includes Gemini's own reply
Gemini expects to see its own previous reply (the Content object it returned, with thought signatures) in the next call. The agent appends `result["content"]` from `call_model()` to state["conversation"], not just the text.

**How enforced:** `model_tools.call_model()` returns a dict with a "content" key (the Content object) and a "text" key (the extracted text). The agent appends result["content"] to the conversation, keeping Gemini's internal state intact.

## Out of Scope

- Conversation memory across multiple messages (each message starts fresh)
- Asking the user questions when information is missing
- An allow-list of which employees may ask about which other employees
- Handling images or non-text messages (already refused by handler.py)
- Retrying failed tool calls
