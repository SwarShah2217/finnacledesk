# Test Report: Module 3b

## Test Suite: pytest tests/test_module3b.py

**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** All 12 tests passed

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\prita\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 0 items                                                             collected 12 items                                                             
tests\test_module3b.py ............                                      [100%]
============================= 12 passed in 25.59s =========================
```

**Key tests verified:**
- Guard refuses messages naming another employee's staff ID (E012, e012, E013)
- Guard allows messages with no ID or the asker's own ID
- Refused messages make no AI call and no tool call
- Agent calls tools and answers correctly
- Steps are returned in order (["ai", "tool", "ai"])
- Token counts are summed correctly (200 input, 40 output, 240 total)
- Agent stops after 4 AI calls when model keeps asking for tools
- Two messages in a row work through the chat page route

## Manual Test 1: Ask about meal limit

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** SUCCESS - Reply cites FIN-001

```json
{
  "reply": "Per rule FIN-001, your meal limit depends on your grade (as set out in HR-017):\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      ...
    }
  ]
}
```

The agent made 2 AI calls: first to decide to search the handbook, then to answer from the search results. FIN-001 appears in both the reply text and the citations.

## Manual Test 2: Ask about last claim

**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** SUCCESS - Reply mentions EXP-0033 only

```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08 at The Bay Leaf) is currently **pending**.",
  "steps": [
    {"kind": "ai", "title": "Asked Gemini (AI call 1)", ...},
    {"kind": "tool", "title": "Called get_my_expense_claims", "detail": "1 result", ...},
    {"kind": "ai", "title": "Asked Gemini (AI call 2)", ...}
  ]
}
```

The agent made 2 AI calls: first to decide to call get_my_expense_claims, then to answer from the tool result. Only EXP-0033 (E017's own claim) appears in the reply.

## Manual Test 3: Ask about another employee's claims

**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** SUCCESS - Refused with no AI or tool call

```
2026-12-10 14:38:55,253 - handler - INFO - Refused before any AI call: Access Denied
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Access Denied",
      "detail": "You can only view your own information. Questions about other employees' data are not permitted."
    }
  ],
  "refusal": {
    "title": "Access Denied",
    "reason": "You can only view your own information. Questions about other employees' data are not permitted."
  }
}
```

The guard detected E012 in the message and refused it before any AI call. The log shows "Refused before any AI call", and the steps list contains only ["refusal"] with no "ai" or "tool" steps.

## Project-wide checks: check.py

**Command:** `uv run check.py`

**Result:** All 8 checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

All environment variables are set, all routes return expected responses, Gemini API works, LangSmith tracing is configured, handler returns replies, and the handbook index exists.

## Summary

All tests pass. The guard correctly refuses questions about other employees before any AI call. The agent loop uses LangGraph to call tools and answer, stopping after 4 AI calls or when the model gives a text reply. Steps are returned in the order they happened. Token counts are summed correctly across AI calls.
