# Execution Plan: Module 2

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text: str) -> list[dict]`

**What it does:** Parse the cleaned handbook text into 12 rule passages using the given `RULE_ID_PATTERN` (matches `### **FIN-001 Title**` format). Each rule is a dict with four fields.

**Changes:**
- Find all rule headings using `RULE_ID_PATTERN.finditer(text)` to get positions, rule IDs, and titles
- For each rule, extract text from the end of its heading to the start of the next heading (or end of text)
- Strip whitespace from the text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with `rule_id`, `title`, `text`, `full_content`

**Why this approach:** Regex gives us exact positions of headings, so we can slice text between them. The given pattern already handles the cleaned format.

---

### 2. `handbook_search.py`
**Function:** `search(question: str) -> List[dict]`

**What it does:** Find the TOP_K (5) most relevant handbook passages for a question.

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract results: metadata (rule_id, title, text, source) and distances
- Calculate score for each as `max(0, min(1, 1 - distance))` to clamp [0, 1]
- Build list of dicts with metadata fields plus score
- Return sorted by score descending (best first)

**Why this approach:** Chroma's `query()` returns distances and metadata. The score formula `1 - distance` converts distance (lower is better) to similarity (higher is better). Clamping handles floating-point edge cases.

---

### 3. `handbook_search.py`
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**What it does:** Extract rule IDs from the reply that the search actually found, preserving order and deduplicating.

**Changes:**
- Extract the set of rule IDs from passages: `found_ids = {p["rule_id"] for p in passages}`
- Find all rule ID matches in reply using `RULE_ID.findall(reply)` (the given pattern)
- Keep only IDs in `found_ids`, preserving first occurrence order
- Use a list to track order and a set to deduplicate: iterate through matches, add to result if not already seen and in found_ids
- Return the ordered list

**Why this approach:** Plain Python with regex and set intersection. No AI call means deterministic results. First-occurrence order matches the docstring requirement.

---

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` (all tests except the live one)
   - Validates splitting, search scoring, and citation filtering with fake data

2. **Build the index:** `uv run build_index.py`
   - Should end with "Rules indexed: 12"

3. **End-to-end test 1:** `uv run ask.py "What is my meal limit?" --as E012`
   - Should cite FIN-001 and only rules the reply actually mentions

4. **End-to-end test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012`
   - Should show no citation for FIN-099 (made-up rule)

5. **Code quality:** `uv run check.py`
   - Should pass every line (linting, type checking)

---

## What We Will NOT Do

- Change the given helpers (`open_collection()`, `embed_question()`)
- Modify the download, cleaning, or embedding logic in `build_index.py`
- Change `handler.py` or `main.py`
- Alter the locked test file `tests/test_module2.py`
- Add caching or optimization beyond the requirements
- Handle multiple handbook versions or dynamic updates (out of scope for Module 2)
