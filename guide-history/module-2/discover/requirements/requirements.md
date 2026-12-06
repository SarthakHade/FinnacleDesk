# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions from the company handbook instead of Gemini's general knowledge. The system finds the most relevant handbook rules, gives them to Gemini as context, and shows only genuinely found rules as sources. This ensures the Finance team can verify every answer against the actual handbook.

## Functional Requirements

### FR1: Split handbook into searchable rules
The system splits the Finance handbook into 12 individual rule passages, one per rule. Each passage contains:
- `rule_id`: The rule identifier (e.g., FIN-001, AUTO-001)
- `title`: The rule title (e.g., "Meals")
- `text`: All content from the end of the rule heading to the start of the next heading, including nested lists and blank lines, with leading/trailing whitespace trimmed
- `full_content`: The embedded text in format `"{rule_id} {title}\n\n{text}"`

**Test:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()` verify that 12 rules are extracted, each has all required fields, FIN-001 contains "2,500", and FIN-001 text does not include FIN-003 content.

### FR2: Find closest passages by semantic similarity
Given a question, the system returns the TOP_K (5) most semantically similar handbook passages, ordered best-match first. Each result includes:
- All metadata fields: `rule_id`, `title`, `text`, `source`
- `score`: A number from 0 to 1 representing similarity, calculated as `max(0, min(1, 1 - cosine_distance))`

The system uses Gemini's embedding model (task type RETRIEVAL_QUERY) to convert the question to a vector, then queries ChromaDB with cosine distance metric.

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` verify that passages are ordered by decreasing score, all scores are in [0, 1], and all required fields are present.

### FR3: Filter citations to only found rule IDs
The system extracts rule IDs that Gemini mentions in its reply and keeps only those that appear in the search results. Rule IDs are returned in the order they first appear in the reply, with no duplicates. Rule IDs follow the pattern `[A-Z]+-\d{3}` (e.g., FIN-001) and matching is case-sensitive.

This prevents showing made-up rule IDs like FIN-099 as sources when Gemini hallucinates rules not in the handbook.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies that FIN-099 is filtered out when only FIN-001 and FIN-003 were found. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms that the handler's citations list excludes fabricated IDs.

## Guardrails

### G1: No hallucinated sources
**What must never happen:** A rule ID that the search did not find must never appear in the citations list, even if Gemini mentions it in the reply.

**How enforced:** The `found_rule_ids()` function uses plain Python string matching (no AI) to extract rule IDs from the reply, then filters them against the list of rule IDs in the passages returned by the search. Only matching IDs are returned.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` verifies that when Gemini mentions FIN-099 (which doesn't exist), it is excluded from citations.

### G2: Complete rule text extraction
**What must never happen:** A rule's text must not include the next rule's heading or content, which would embed incorrect information into the vector index.

**How enforced:** The `split_into_rules()` function uses the given `RULE_ID_PATTERN` regex to find all rule headings, then extracts text between consecutive headings (or to the end of the document for the last rule).

**Test:** `test_each_rule_has_its_id_title_and_text()` verifies that FIN-001 text does not contain "FIN-003".

### G3: Score validity
**What must never happen:** Similarity scores outside the [0, 1] range could mislead users about match quality.

**How enforced:** The score calculation clamps the result: `max(0, min(1, 1 - distance))`.

**Test:** `test_passages_are_best_first_with_all_their_fields()` verifies all scores satisfy `0.0 <= s <= 1.0`.

## Testing Strategy

**Unit tests (no API key required):**
- `tests/test_module2.py` uses the saved handbook copy, a fake embedder that returns fixed vectors, and an ephemeral ChromaDB collection
- Tests verify splitting, search ordering, score calculation, and citation filtering
- These tests run on every change with `uv run pytest tests/test_module2.py`

**Integration test (requires API key):**
- `test_live_the_meal_question_finds_fin_001()` (marked `@pytest.mark.live`, skipped by default) uses the real index and embedding API to verify "What is my meal limit?" finds FIN-001 in top 3

**Manual verification:**
- `uv run build_index.py` must end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099
- `uv run check.py` must pass every lint check
