# Requirements Verification Questions: Module 2

## 1. Rule text boundaries
When splitting the handbook, where exactly should each rule's text end?

A. At the next rule heading (starting with ###)  
B. At the next section heading (## or ###)  
C. At two blank lines in a row  
D. Other (please describe)

**Recommended:** A — The docstring says "from the end of its heading to the start of the next heading", and the test checks that FIN-001's text has no FIN-003 in it.

[Answer]:From the end of its heading to the next rule heading, or to the end of the handbook.

---

## 2. Full content format
What should the `full_content` field contain for indexing?

A. `"{rule_id} {title}\n\n{text}"`  
B. `"{rule_id}: {title}\n{text}"`  
C. Just the text without ID or title  
D. Other (please describe)

**Recommended:** A — The docstring specifies this exact format, which puts the rule ID and title at the top so Gemini sees them first.

[Answer]:A. `"{rule_id} {title}\n\n{text}"`

---

## 3. Score clamping
If Chroma returns a distance outside the expected 0-2 range (for cosine), should we clamp the score?

A. Yes, clamp to [0, 1] using max(0, min(1, score))  
B. No, let it be negative or above 1 if that happens  
C. Raise an error if it's out of range  
D. Other (please describe)

**Recommended:** A — The test checks "all(0.0 <= s <= 1.0 for s in scores)", and clamping is defensive against floating-point quirks.

[Answer]:A. Yes, clamp to [0, 1] using 1 minus the cosine distance, kept between 0 and 1

---

## 4. Rule ID extraction order
When a reply mentions the same rule ID twice (e.g., "FIN-001 covers meals (FIN-001)"), how many times should it appear in the result?

A. Once, at the position it first appears  
B. Twice, preserving every mention  
C. Once, at the position it last appears  
D. Other (please describe)

**Recommended:** A — The docstring says "in the order the reply first names them", which means deduplicated and sorted by first occurrence.

[Answer]:A. Once, at the position it first appears. Plain Python, no AI call.

---

## 5. Invalid rule ID format
If the reply mentions something that looks almost like a rule ID (e.g., "FIN-99" with two digits, or "fin-001" lowercase), should we consider it?

A. No, only exact pattern matches: capital letters, hyphen, three digits  
B. Yes, try to match it case-insensitively  
C. Yes, accept two or three digits  
D. Other (please describe)

**Recommended:** A — The given `RULE_ID` pattern is `r"\b[A-Z]+-\d{3}\b"`, which requires capitals and exactly three digits.

[Answer]:A. No, only exact pattern matches: capital letters, hyphen, three digits

---

## 6. Empty or whitespace-only rule text
If a rule heading appears but has no text before the next heading, what should we do?

A. Include it with empty text (`text = ""`)  
B. Skip it entirely  
C. Raise an error  
D. Other (please describe)

**Recommended:** A — The handbook format is controlled, but including empty rules is safer than filtering, and the embedding will handle it.

[Answer]: A. Include it with empty text (`text = ""`)

---

## 7. Error handling when index doesn't exist
If `search()` is called but the index hasn't been built yet, what should happen?

A. `search()` catches the error and returns an empty list  
B. `search()` lets `open_collection()` raise its FileNotFoundError, so the user sees "Please run: uv run build_index.py"  
C. `search()` returns a default error message  
D. Other (please describe)

**Recommended:** B — You said the given `open_collection()` raises a clear error, and `search()` doesn't catch it, so the message reaches the user directly.

[Answer]: B. Let open_collection() raise its FileNotFoundError

---

## Assumptions

1. **The handbook format is stable:** Each rule starts with `### **RULE-ID Title**` (after cleaning), and there are exactly 12 rules in the saved handbook.

2. **Chroma distance is cosine:** The collection metadata sets `"hnsw:space": "cosine"`, so distances are in [0, 2], and the score formula is `1 - distance`.

3. **TOP_K is sufficient:** The constant `TOP_K = 5` gives enough context for Gemini without overwhelming the prompt.

4. **Handler.py correctly uses our functions:** We trust that `handler.py` calls `search()` and `found_rule_ids()` correctly, as given.

5. **Tests define correctness:** The locked tests are the source of truth for behavior; if the tests pass, the requirements are met.
