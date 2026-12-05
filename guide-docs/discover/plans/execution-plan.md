# Execution Plan - Module 2

## Deliverable

Implement three functions that enable retrieval-augmented generation over the Finance handbook:
1. `split_into_rules()` in `build_index.py`
2. `search()` in `handbook_search.py`  
3. `found_rule_ids()` in `handbook_search.py`

## Files to Change

### 1. `build_index.py` - Add rule splitting logic
**Function:** `split_into_rules(text: str) -> list[dict]`

**What it does:** Parses the cleaned handbook markdown to extract each rule as a separate passage.

**Implementation approach:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings (returns match objects with position and groups)
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from end of current heading to start of next heading (or end of document)
- Strip leading/trailing whitespace from text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Edge cases handled:**
- Last rule: text runs to end of document
- Empty rules: text may be empty string (stripped)

### 2. `handbook_search.py` - Add search function
**Function:** `search(question: str) -> List[dict]`

**What it does:** Finds the TOP_K (5) most relevant handbook passages for a question.

**Implementation approach:**
- Call `embed_question(question)` to get query vector
- Call `open_collection()` to get ChromaDB collection
- Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Extract results from ChromaDB's response structure (ids, distances, metadatas)
- For each result, calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- Build result dicts with metadata fields (rule_id, title, text, source) plus score
- Return results (already ordered best-first by ChromaDB)

**ChromaDB query response structure:**
```python
{
    'ids': [['FIN-001', 'FIN-003', ...]],           # nested list
    'distances': [[0.15, 0.42, ...]],               # nested list
    'metadatas': [[{...}, {...}, ...]],             # nested list of dicts
    'documents': [[...]]                            # nested list (not used)
}
```

### 3. `handbook_search.py` - Add citation filtering
**Function:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`

**What it does:** Extracts rule IDs from the reply that actually appear in the search results.

**Implementation approach:**
- Build a set of valid rule IDs from passages: `{p["rule_id"] for p in passages}`
- Use `RULE_ID.finditer(reply)` to find all rule ID mentions in order
- For each match, check if the ID is in the valid set
- Keep only first occurrence of each ID (use a set to track seen IDs)
- Return list preserving order of first mention

**Example:** 
- Reply: "Per FIN-099 and FIN-001, meals are covered (FIN-001)."
- Passages: [{"rule_id": "FIN-001"}, {"rule_id": "FIN-003"}]
- Result: ["FIN-001"] (FIN-099 filtered, FIN-001 appears once)

## Tests

**Unit tests (run with every change):**
- `uv run pytest tests/test_module2.py` - All existing tests must pass
- Uses fake embedder and ephemeral ChromaDB (no API key needed)
- Verifies: 12 rules split, search ordering, score range, citation filtering

**Integration verification (after implementation):**
- `uv run build_index.py` - Must show "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` - Must cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` - Must not cite FIN-099

**Code quality:**
- `uv run check.py` - All linting/formatting checks must pass

## What Will NOT Be Done

The following are explicitly out of scope for this module:

- **No changes to given functions:** `open_collection()`, `embed_question()`, `embed_passages()`, `build_index()`, `download_handbook()`, `clean_markdown()`
- **No changes to handler.py:** Citation display logic is already implemented
- **No changes to main.py or ui/**: Web interface is unchanged
- **No changes to tests/test_module2.py:** Test file is locked
- **No new dependencies:** Use only existing imports (re, chromadb, genai)
- **No configuration changes:** ChromaDB settings, TOP_K constant, RULE_ID patterns remain as-is
- **No error handling additions:** Functions follow existing patterns (raise on missing index, return empty list on no results)

## Implementation Order

1. **Split rules** (`split_into_rules()`) - Foundation for indexing
2. **Search** (`search()`) - Core retrieval functionality  
3. **Filter citations** (`found_rule_ids()`) - Prevents hallucinated sources
4. **Run all tests** - Verify all three functions work together
5. **Build index and test manually** - End-to-end verification
