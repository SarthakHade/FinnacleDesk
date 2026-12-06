# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When extracting a rule's text, the handbook shows nested content (like bullet points under AUTO-001 conditions). Should the text include everything up to the next `###` heading, including all nested content and blank lines?

**Options:**
- A. Yes, capture everything including nested lists and blank lines (recommended)
- B. Only the first paragraph after the heading
- C. Stop at the first blank line
- D. Other (please describe)

**Recommendation:** A - The tests check that "2,500" appears in FIN-001 text (which is in a nested list), so we need all nested content.

[Answer]:A

---

## Question 2: Score calculation edge case
Chroma returns cosine distance (0 to 2, where 0 is identical). The score formula is `1 - distance`. If distance exceeds 1 (opposite vectors), should the score be clamped to 0, or can it go negative?

**Options:**
- A. Clamp to [0, 1] range using max(0, min(1, 1 - distance)) (recommended)
- B. Allow negative scores
- C. Clip only the lower bound at 0
- D. Other (please describe)

**Recommendation:** A - The requirement says "score from 0 to 1", so we should clamp both ends.

[Answer]:A

---

## Question 3: Rule ID extraction order
When finding rule IDs in the reply, if Gemini mentions "FIN-001" twice (like "Per FIN-001... more details in FIN-001"), should we return it once or twice?

**Options:**
- A. Return each ID only once, at its first mention (recommended)
- B. Return duplicate IDs for each mention
- C. Return IDs sorted alphabetically regardless of mention order
- D. Other (please describe)

**Recommendation:** A - The requirement says "in the order the reply first names them", which implies first occurrence only.

[Answer]:A

---

## Question 4: Case sensitivity in rule ID matching
Should `found_rule_ids()` match rule IDs case-sensitively (FIN-001 only) or case-insensitively (fin-001, Fin-001)?

**Options:**
- A. Case-sensitive only - exactly FIN-001 (recommended)
- B. Case-insensitive - fin-001 matches
- C. Uppercase the reply text before matching
- D. Other (please describe)

**Recommendation:** A - The handbook and tests use uppercase IDs consistently (FIN-001, AUTO-001), and the RULE_ID pattern expects uppercase.

[Answer]:A

---

## Question 5: Empty search results
If the handbook index is missing or the search returns no passages, should `search()` return an empty list or raise an exception?

**Options:**
- A. Return empty list [] (recommended)
- B. Raise FileNotFoundError
- C. Return None
- D. Other (please describe)

**Recommendation:** A - The handler already checks `_INDEX_EXISTS` and continues gracefully without handbook context if the search fails. An empty list fits this pattern.

[Answer]:A

---

## Assumptions

1. **Whitespace handling:** Leading/trailing whitespace in rule text should be stripped, as tests compare content including "2,500" directly.

2. **Heading format is consistent:** All rules follow the pattern `### **RULE-ID Title**` as shown in the handbook, and the given `RULE_ID_PATTERN` regex correctly captures them.

3. **ChromaDB distance metric:** The collection uses `"hnsw:space": "cosine"` as already set in `build_index.py`, so the query returns cosine distances.

4. **TOP_K constant:** The search returns exactly `TOP_K` (5) results if available, or fewer if the handbook has fewer rules. No filtering by minimum score.

5. **Full content format:** The `full_content` field format `"{rule_id} {title}\n\n{text}"` matches what Gemini will embed, as this is what goes into the vector index.

6. **Rule ID regex in reply:** The pattern `RULE_ID` in `handbook_search.py` (`\b[A-Z]+-\d{3}\b`) correctly matches any valid rule ID (FIN-001, AUTO-001, HR-017, etc.) with word boundaries.
