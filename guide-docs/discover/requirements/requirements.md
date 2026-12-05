# Requirements: Module 1 - The Gemini Call

## Goal

Implement `call_gemini(message_text, system_instruction)` to send a question to Google's Gemini API and return the answer with accurate token counts. The function must handle transient failures with automatic retries and report the real API costs to LangSmith for observability.

## Functional Requirements

### FR1: Send Question to Gemini
The function accepts a user message and a system instruction, sends both to Gemini using the `google-genai` library, and returns the AI's reply.

**How it works:**
- Create a client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call the API: `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- Extract the reply from `response.text`, returning empty string `""` if the response has no text

**Test:** `test_it_returns_the_answer` verifies the reply comes back; `test_it_sends_the_question_and_the_instruction` confirms both message and instruction reach the API.

### FR2: Return Real Token Counts
The function reads the actual token counts from Gemini's response metadata and returns them in the exact format LangSmith expects, never estimating or inventing numbers.

**How it works:**
- Read from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- Return as: `{"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}`

**Test:** `test_it_returns_the_real_token_counts` asserts the counts match the mock response values exactly, with the error message "Read the counts from the response's usage_metadata; never make them up."

### FR3: Measure Call Duration
The function reports how long the call took, measured as the total wall-clock time from entry to exit, including all retry attempts and wait times.

**How it works:**
- Record `start_time = time.time()` at function entry
- Calculate `duration = time.time() - start_time` before returning
- Include this in the return dict as `"duration": duration`

**Test:** `test_it_reports_how_long_the_call_took` checks that duration is a number >= 0.

### FR4: Retry on Transient Failures
When a Gemini call fails (network error, overload, timeout), the function automatically retries with exponential backoff. It makes at most 3 attempts total before giving up.

**How it works:**
- Use tenacity's `Retrying` context manager wrapped around the API call
- Configure: `stop=stop_after_attempt(3)` and `wait=wait_exponential(multiplier=1, min=1, max=4)`
- Retry on all exceptions—this handles RuntimeError (as shown in tests), network errors, and other transient issues

**Test:** `test_a_failure_is_retried` verifies a single failure leads to a second successful attempt. `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before raising an error.

### FR5: Raise Error After All Retries Fail
If all 3 attempts fail, the function raises `GeminiAPIError` with a short, clear message so the handler can show a friendly reply to the user.

**How it works:**
- When tenacity exhausts all retries, catch the exception and raise `GeminiAPIError("Gemini API call failed after 3 attempts")`
- Keep the message simple—handler.py provides the user-facing text

**Test:** `test_it_gives_up_after_three_attempts` expects `GeminiAPIError` to be raised.

## Guardrails

### G1: API Key Security
The API key must never appear in logs, error messages, test output, or any file other than `.env`.

**How code enforces this:**
- Key is read only via `os.getenv("GEMINI_API_KEY")`
- No logging of the key value
- Error messages contain no key fragments
- The `@traceable` decorator sends metrics to LangSmith but not the key itself

**Test:** Manual check with `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` before commit finds nothing.

### G2: Preserve LangSmith Tracing
The existing `@traceable` decorator must remain untouched, so LangSmith receives one trace entry per logical call with accurate token counts and costs.

**How code enforces this:**
- Do not add, remove, or modify the `@traceable` line
- Retry logic wraps only the internal API call, not the whole function, so LangSmith sees one entry even with retries
- Return dict includes `usage_metadata` with the exact keys LangSmith expects

**Test:** The decorator stays on line 25 (above the function definition), unchanged from the original file.

### G3: No Changes to Given Files
Only `gemini_client.py` body of `call_gemini()` changes. All other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`, `pyproject.toml`) remain exactly as provided.

**How code enforces this:**
- The implementation only fills the function body between the docstring and the existing `raise NotImplementedError` line
- No imports are added (all needed imports are already present)
- No changes to MODEL_NAME, GeminiAPIError, or any other module-level code

**Test:** Only `gemini_client.py` appears in `git diff`; all tests pass with the locked test file unchanged.

## Return Value Contract

The function returns a dict with exactly these keys:

```python
{
    "reply": str,                    # The AI's answer, or "" if none
    "usage_metadata": {              # Real counts from response.usage_metadata
        "input_tokens": int,         # From prompt_token_count
        "output_tokens": int,        # From candidates_token_count
        "total_tokens": int          # From total_token_count
    },
    "duration": float                # Seconds from entry to exit
}
```

This contract is verified by the test suite and consumed by `handler.py` to build the response shown in the chat UI.
