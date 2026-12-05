# Execution Plan: Module 1 - The Gemini Call

## Scope

This module implements one function body: `call_gemini()` in `gemini_client.py`. All other files remain unchanged.

## Files to Change

### 1. `gemini_client.py` (modify)
**What changes:** Replace the `raise NotImplementedError(...)` line in the `call_gemini()` function body with the implementation.

**Why:** This is the only piece missing from the working application—handler.py already calls this function and displays its results.

**Lines affected:** Approximately lines 27-28 (the function body between the docstring and the current NotImplementedError).

**What stays the same:**
- All imports at the top (already present: `time`, `os`, `genai`, `types`, `traceable`, `tenacity`)
- The `MODEL_NAME = "gemini-3.5-flash-lite"` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above `call_gemini()`
- The function signature and docstring

## Implementation Order

### Step 1: Set up timing and retry wrapper
- Record start time with `time.time()`
- Create a tenacity `Retrying` object with the retry configuration
- This establishes the structure: measure duration and wrap the API call for retries

### Step 2: Make the API call inside the retry wrapper
- Create the Gemini client with the API key from environment
- Call `client.models.generate_content()` with the message, model name, and config
- This is the core action—sending the question to Gemini

### Step 3: Extract and return the response data
- Get the reply text from `response.text` (empty string if missing)
- Build the usage_metadata dict from `response.usage_metadata` token counts
- Calculate duration and return the complete dict
- This packages the result in the format handler.py expects

### Step 4: Handle retry exhaustion
- Catch the exception when all 3 retry attempts fail
- Raise `GeminiAPIError` with the simple message
- This ensures the handler can show a friendly message to the user

## Tests to Run

### Unit tests (fake Gemini)
```bash
uv run pytest tests/test_module1.py
```

**Expected:** All tests pass except the `@pytest.mark.live` test (which is skipped by default). This confirms the logic works with the test doubles.

### CLI test (real Gemini)
```bash
uv run ask.py "What is FinnacleDesk?" --as E012
```

**Expected:** Prints a reply from Gemini and usage section showing real token counts (input, output, total all > 0).

### Full validation
```bash
uv run check.py
```

**Expected:** All 7 checks pass, including the Gemini API check and the chat endpoint check.

### Manual chat page test
Start the server and test through the web UI:
```bash
uv run uvicorn main:app --host 127.0.0.1 --port 8000
```
Then POST to `http://127.0.0.1:8000/api/chat` with a test message.

**Expected:** Response includes reply, steps, and usage with real token counts.

## What We Will Not Do

- **No changes to other files:** handler.py, main.py, ask.py, check.py, ui/, and tests/test_module1.py stay exactly as given
- **No new imports:** All needed libraries are already imported in gemini_client.py
- **No configuration changes:** MODEL_NAME and pyproject.toml versions stay as specified
- **No extra test files for now:** We'll run the locked test file; we can add custom tests later if needed
- **No logging of sensitive data:** No debug logs that might expose the API key
- **No changes to the LangSmith integration:** The @traceable decorator and its parameters stay unchanged

## Success Criteria

The module is complete when:
1. All unit tests pass (pytest output shows "passed")
2. The CLI test returns a real answer with token counts
3. All validation checks pass (check.py shows 7/7)
4. The implementation is in gemini_client.py only
5. No API keys appear in staged files (key check returns empty)

This is a small, focused change—about 15-20 lines of implementation code inside one function body.
