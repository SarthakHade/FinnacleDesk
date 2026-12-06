# Test Report - Module 2

## Unit Tests

**Command:** `uv run pytest tests/test_module2.py -v`

**Result:** ✅ All tests passed

```
============================= test session starts =============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\gaura\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                             collected 7 items                                                              
tests\test_module2.py ......s                                            [100%]
======================== 6 passed, 1 skipped in 3.97s =========================
```

**Tests verified:**
- ✅ `test_the_handbook_splits_into_its_12_rules` - Handbook correctly splits into 12 rules
- ✅ `test_each_rule_has_its_id_title_and_text` - Each rule has all required fields, FIN-001 contains "2,500", text doesn't include next rule
- ✅ `test_the_closest_rule_comes_first` - FIN-003 is returned first with score > 0.99
- ✅ `test_passages_are_best_first_with_all_their_fields` - Results ordered by score, all scores in [0,1], all fields present
- ✅ `test_only_rule_ids_the_search_found_are_kept` - FIN-099 filtered out, only FIN-001 kept
- ✅ `test_a_made_up_rule_is_never_shown_as_a_source` - Handler citations exclude FIN-099 when not found
- ⏭️ `test_live_the_meal_question_finds_fin_001` - Skipped (requires RUN_LIVE=1)

## Index Building

**Command:** `uv run build_index.py`

**Result:** ✅ Success - 12 rules indexed

Final output:
```
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

## Integration Tests

### Test 1: Meal limit query (valid rule)

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** ✅ FIN-001 cited correctly

Reply excerpt:
```
Your meal limit depends on your grade (as set out in HR-017):
* Grade 1: ₹1,500 (FIN-001)
* Grade 2: ₹2,000 (FIN-001)
* Grade 3: ₹2,500 (FIN-001)
```

Citations:
```json
"citations": [
  {
    "id": "FIN-001",
    "title": "Meals",
    "score": 0.72
  }
]
```

**Verification:** ✅ Only FIN-001 appears in citations, even though reply mentions HR-017 (which wasn't found by search)

### Test 2: Hallucinated rule query

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

**Result:** ✅ No citations shown (FIN-099 doesn't exist)

Reply:
```
The handbook passages provided do not cover rule FIN-099. 
Please ask the Finance team for assistance with this question.
```

Citations: (none)

Confidence:
```json
"confidence": {
  "level": "unsure",
  "score": 0.75,
  "note": "The answer cites no handbook rule."
}
```

**Verification:** ✅ FIN-099 correctly excluded from citations since it's not in the handbook

## Code Quality Checks

**Command:** `uv run check.py`

**Result:** ✅ All checks passed

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

Checks verified:
- ✅ All .env settings have values
- ✅ GET / returns the chat page
- ✅ GET /api/employees returns staff list
- ✅ POST /api/chat returns reply, steps, usage
- ✅ Gemini answers test question
- ✅ LangSmith tracing is configured
- ✅ handle() returns a reply
- ✅ Handbook index exists

## Summary

All module 2 requirements are verified and working:
1. ✅ Handbook splits into 12 rules with correct structure
2. ✅ Search returns closest passages with scores from 0 to 1
3. ✅ Citations filter out hallucinated rule IDs
4. ✅ All unit tests pass
5. ✅ Index builds successfully
6. ✅ Real queries work correctly
7. ✅ Code quality checks pass
