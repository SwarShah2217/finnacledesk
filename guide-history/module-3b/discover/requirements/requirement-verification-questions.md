# Requirement Verification Questions: Module 3b

## Question 1: Staff ID pattern matching
The guard needs to find staff IDs in the user's message. Should the pattern match:
- A) Only exact format `E` followed by exactly 3 digits (E012, E017)
- B) `E` followed by 3 or more digits (E012, E0123)
- C) `E` followed by 2 or more digits (E12, E012, E0123)
- D) Other (please describe)

**Recommended: A** - The test examples use exactly 3 digits (E012, e012, E013), and `employees.csv` likely follows this pattern.

[Answer]:The letter E, in capitals or not, followed by three or four digits, as a whole word.

## Question 2: Case sensitivity in staff ID detection
The tests show "e012" (lowercase) should be detected. Should the guard:
- A) Match only `E` and `e` as the prefix (case-insensitive E only)
- B) Match the entire ID case-insensitively (e012, E012, e012, E012 all match)
- C) Match any case variation (E012, e012, EO12, etc.)
- D) Other (please describe)

**Recommended: A** - The tests use "e012" and "E012", suggesting case-insensitive prefix matching is sufficient.

[Answer]:The letter E, in capitals or not, followed by three or four digits, as a whole word.

## Question 3: Partial staff ID matches
If the message contains "E01" or "E0123", should the guard:
- A) Ignore it (only match the exact 3-digit pattern)
- B) Treat it as a potential staff ID and refuse
- C) Match any pattern starting with E followed by digits
- D) Other (please describe)

**Recommended: A** - Staff IDs follow a consistent format; partial matches are likely false positives.

[Answer]:  B Treat it as a potential staff ID and refuse

## Question 4: LangGraph state structure
What should the agent's state TypedDict contain? Should it include:
- A) conversation (list of Content objects), steps (list), usage counters, tool_results, reply (str), ai_calls (int)
- B) Only conversation and reply
- C) All the fields from the return dict plus conversation
- D) Other (please describe)

**Recommended: A** - The agent needs to track conversation history for the model, accumulate steps as they happen, count AI calls to enforce the limit, collect tool results, and build the final reply.

[Answer]:The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order.

## Question 5: When to stop the agent loop
The edge after the model step should stop (go to END) when:
- A) The model returns text with no tool calls, OR ai_calls >= MAX_AI_CALLS
- B) Only when the model returns text with no tool calls
- C) Only when ai_calls >= MAX_AI_CALLS
- D) Other (please describe)

**Recommended: A** - The agent stops naturally when the model gives a text answer, but also stops as a safety limit after 4 AI calls even if the model keeps asking for tools.

[Answer]: Stop after max 4 calls, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team

## Question 6: Order of steps in the result
The tests check that steps are in order: ["ai", "tool", "ai"]. Should the agent:
- A) Append each step to state["steps"] immediately when it happens (in the node that does the work)
- B) Collect steps in a temporary list and sort them at the end
- C) Build the steps list from conversation history after the loop finishes
- D) Other (please describe)

**Recommended: A** - Appending steps as they happen (each node appends its own step) naturally keeps them in order and is simpler than reconstructing order later.

[Answer]: A) Append each step to state["steps"] immediately when it happens (in the node that does the work)

---

## Assumptions

1. **Staff ID format:** Staff IDs are always `E` (case-insensitive) followed by exactly 3 digits, based on the test examples and typical employee ID patterns.

2. **Guard runs first:** `handler.py` calls `guard.refusal_for()` before `agent.answer()`, so the agent never sees refused messages.

3. **LangGraph StateGraph:** The agent uses LangGraph 1.2.16's `StateGraph` with typed state, nodes for model and tool steps, and conditional edges.

4. **State changes in nodes only:** LangGraph's design ignores state mutations in edge functions; all state updates happen inside node functions.

5. **Conversation format:** Gemini uses `google.genai.types.Content` objects with role and parts; the agent maintains a list of these in state.

6. **Helper functions:** The agent uses the provided helpers from `model_tools.py` exactly as they are, without reimplementing their logic.

7. **Tool call batching:** Gemini may request multiple tools in one response; the agent calls them all before returning to the model.

8. **Empty reply handling:** If the agent hits the 4-call limit without getting a text reply, it returns an empty string as the reply (the handler converts this to a Finance team message).
