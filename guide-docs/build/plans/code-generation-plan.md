# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Store each match's start position, rule_id (group 1), and title (group 2)
- [x] Loop through matches with index to get next match's position
- [x] For each rule, extract text from end of heading line to start of next heading (or end of text)
- [x] Strip whitespace from extracted text
- [x] Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list

**Key implementation details:**
- Use `match.end()` to skip the heading line itself
- For the last rule, slice to `len(text)`
- Handle edge case: empty text after stripping (keep as empty string)

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get query vector as a list of floats
- [x] Call `open_collection()` to get the ChromaDB collection object
- [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract the first (and only) element from nested lists: ids[0], distances[0], metadatas[0]
- [x] Zip together ids, distances, and metadatas to iterate through results
- [x] For each result: calculate score as max(0.0, min(1.0, 1.0 - distance))
- [x] Build dict combining metadata fields and score
- [x] Return list of passage dicts

**Key implementation details:**
- ChromaDB query returns nested lists (batch format), so access `[0]` to get the single query's results
- Metadata already contains rule_id, title, text, source
- Results are already ordered best-first by ChromaDB

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Initialize empty result list and empty "seen" set
- [x] Use `RULE_ID.finditer(reply)` to find all rule ID matches in reply
- [x] For each match, extract the matched rule ID string
- [x] Check if ID is in valid set AND not in seen set
- [x] If both conditions true: append to result list and add to seen set
- [x] Return result list

**Key implementation details:**
- Match object `.group()` returns the full matched string
- Order is preserved by iterating through finditer() results
- Duplicates are removed by tracking seen IDs

### Step 4: Run unit tests
- [x] Execute `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test skipped automatically)
- [x] If failures occur, debug and fix before proceeding

### Step 5: Build the index with real handbook
- [x] Execute `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

### Step 6: Test with real queries
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify FIN-001 appears in citations
- [x] Verify only rules mentioned in reply appear in citations
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify FIN-099 does NOT appear in citations (hallucinated rule)

### Step 7: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass
- [x] Fix any linting/formatting issues if needed

## Success Criteria

All steps must be completed and all checkboxes ticked. Final verification:
- Unit tests pass
- Index builds with 12 rules
- Real queries cite correct rules
- Hallucinated rules are filtered out
- Code passes all quality checks
