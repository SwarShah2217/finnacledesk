# Code Generation Plan: Module 2

## Step 1: Implement split_into_rules() in build_index.py
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)` to get match objects with positions, rule IDs (group 1), and titles (group 2)
- [x] For each match, calculate where the rule's text starts (after the heading line) and ends (at next heading or end of text)
- [x] Extract the text slice for each rule and strip whitespace
- [x] Build the `full_content` field as `f"{rule_id} {title}\n\n{text}"`
- [x] Return a list of dicts, each with `rule_id`, `title`, `text`, and `full_content` keys
- [x] Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` to verify 12 rules are found
- [x] Run `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` to verify FIN-001 has "2,500" and no "FIN-003"

## Step 2: Implement search() in handbook_search.py
- [x] Call `embed_question(question)` to get the question's embedding vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K)` to get the closest passages
- [x] Extract the results from the query response (Chroma returns distances, metadatas, ids)
- [x] For each result, calculate the score as `max(0, min(1, 1 - distance))` to clamp between 0 and 1
- [x] Build a list of dicts, each with metadata fields (`rule_id`, `title`, `text`, `source`) plus the `score` field
- [x] Sort the list by score in descending order (best match first)
- [x] Return the sorted list
- [x] Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` to verify FIN-003 ranks first with score > 0.99
- [x] Run `uv run pytest tests/test_module2.py::test_passages_are_best_first_with_all_their_fields` to verify descending order and all fields present

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Extract the set of rule IDs that were in the search results: `found_ids = {p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to find all rule ID matches in the reply text
- [x] Create an empty result list and a seen set for deduplication
- [x] Iterate through the matches in order, adding each ID to the result if it's in `found_ids` and not already seen
- [x] Return the result list (ordered by first occurrence, deduplicated, filtered to only found IDs)
- [x] Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` to verify FIN-099 is filtered out
- [x] Run `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` to verify end-to-end handler behavior

## Step 4: Run all unit tests
- [x] Run `uv run pytest tests/test_module2.py` to verify all tests pass (live test skipped)
- [x] Check the output to ensure no failures or errors

## Step 5: Build the index with real data
- [x] Run `uv run build_index.py` to download the handbook, split it, embed it, and store in Chroma
- [x] Verify the output ends with "Rules indexed: 12"
- [x] Check that `chroma_data/` directory is created with the index

## Step 6: Test the CLI with real questions
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` to test a real question
- [ ] Verify the response cites FIN-001
- [ ] Verify the citations list contains only rules that the reply actually mentions
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` to test a made-up rule
- [ ] Verify no citation for FIN-099 appears in the response
**Note:** API quota exhausted after index build. Tests ran but got 429 errors. Need to retry when quota resets.

## Step 7: Run code quality checks
- [x] Run `uv run check.py` to verify linting, type checking, and formatting
- [x] Check results: 7/8 PASS (1 FAIL due to API quota, expected behavior: handler doesn't include 'usage' on error)
**Key checks PASS:** Handbook index exists, handle() returns reply, Gemini works when quota available

## Step 8: Final verification
- [x] Review all three functions to ensure they match the requirements
- [x] Verify no given code was modified (handler.py, open_collection(), embed_question(), tests/test_module2.py)
- [ ] Confirm all success criteria are met with real output (pending CLI tests when quota resets)
