# Requirements: Module 2 RAG over the Handbook

## Goal
Build retrieval-augmented generation (RAG) for FinnacleDesk so it answers finance questions from the company handbook instead of Gemini's general knowledge. The finance team must be able to verify every source citation, so only rule IDs the search actually found can appear as sources — made-up rule IDs like FIN-099 must never appear.

## Functional Requirements

### FR1: Split handbook into searchable passages
The handbook must be parsed into 12 individual rule passages, one per rule. Each passage contains:
- `rule_id`: The rule identifier (e.g., FIN-001)
- `title`: The rule title (e.g., Meals)
- `text`: The rule's content, from the end of its heading to the start of the next rule heading (or end of handbook)
- `full_content`: Formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" but not "FIN-003", proving text boundaries are correct.

### FR2: Find relevant passages by semantic similarity
Given a question, find the 5 (TOP_K) most relevant handbook passages using embeddings and cosine similarity. Each result includes:
- All metadata fields: `rule_id`, `title`, `text`, `source`
- `score`: Relevance from 0 to 1, calculated as `1 - cosine_distance`, clamped to [0, 1]
- Results sorted best-first (highest score first)

**Test:** `test_the_closest_rule_comes_first()` verifies the fake embedder points to FIN-003 and that rule appears first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks descending score order, 0-1 range, and all required fields present.

### FR3: Validate cited rule IDs against search results
Extract rule IDs from Gemini's reply and return only those that appear in the search results. This prevents hallucinated rule IDs from becoming sources. Rules appear:
- Once each (deduplicated)
- In the order the reply first mentions them
- Only if they match the pattern `[A-Z]+-\d{3}` exactly (capitals, hyphen, three digits)
- Only if they were in the search results

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies FIN-099 (not in search results) is filtered out but FIN-001 (in results) is kept. `test_a_made_up_rule_is_never_shown_as_a_source()` checks end-to-end that the handler shows only FIN-001 as a citation when the reply mentions both FIN-001 and FIN-099.

## Guardrails

### G1: No secrets in code or logs
API keys stay in `.env` and are never printed, logged, or committed. The key check command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing before commit.

**Why:** Leaked keys allow unauthorized API usage and cost.

**How:** Code never reads or displays `.env` contents. All key access uses `os.getenv()`.

### G2: Never show made-up rule IDs as sources
If Gemini cites a rule ID the search didn't find (e.g., FIN-099), that ID must not appear in the response's citations list.

**Why:** The finance team must be able to verify every source. A hallucinated rule ID makes the answer unverifiable and breaks trust.

**How:** `found_rule_ids()` filters the reply's IDs against the search results using plain Python string matching (no AI call), ensuring deterministic results.

### G3: Don't modify given code
The given helpers (`open_collection()`, `embed_question()`, download, embedding, `handler.py`, tests) must not change. Only `split_into_rules()`, `search()`, and `found_rule_ids()` are ours to implement.

**Why:** This module focuses on RAG mechanics; the given code already works correctly.

**How:** Only edit the three specified functions in `build_index.py` and `handbook_search.py`.

### G4: Fail clearly when index doesn't exist
If `search()` is called before `build_index.py` has run, the error from `open_collection()` must reach the caller unchanged, displaying: "The handbook index is missing. Please run: uv run build_index.py"

**Why:** A clear error message tells the user exactly what to do.

**How:** `search()` calls `open_collection()` without try-except, letting its FileNotFoundError propagate.

## How Each Requirement Will Be Tested

| Requirement | Test Method | Success Criteria |
|-------------|-------------|------------------|
| FR1: Split handbook | `pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` | 12 rules extracted, FIN-001 text contains "2,500" but not "FIN-003" |
| FR2: Semantic search | `pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` | FIN-003 ranks first, scores descending, all in [0, 1], all fields present |
| FR3: Validate citations | `pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` | FIN-099 never appears as citation, FIN-001 does |
| G1: No secrets | `git diff --cached --name-only \| xargs grep -lsE "AIza..."` before commit | Command finds nothing |
| G2: No made-up IDs | `uv run ask.py "What does rule FIN-099 say?" --as E012` | No citation for FIN-099 shown |
| G3: Given code unchanged | Manual review of `git diff` | Only `build_index.py` and `handbook_search.py` modified |
| G4: Clear error | Call `search()` before building index | FileNotFoundError with "Please run: uv run build_index.py" |
| All together | `uv run pytest tests/test_module2.py` | All tests pass |
| Code quality | `uv run check.py` | Every line PASS |
