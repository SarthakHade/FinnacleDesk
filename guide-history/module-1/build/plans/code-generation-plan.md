# Code Generation Plan: Module 1 - Implement call_gemini()

## Overview
Implement the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` to call Gemini's API, handle retries, and return the response with accurate token counts.

## Implementation Steps

### Step 1: Set up timing measurement
- [x] Record the start time using `time.time()` at the beginning of the function
- [x] This captures when the function begins, so we can measure total duration including retries

**Why:** The duration field must include all retry attempts and waits, so we start the clock immediately.

---

### Step 2: Create the retry wrapper
- [x] Import `Retrying` from tenacity at the top (already imported)
- [x] Create a `Retrying` object with configuration:
  - `stop=stop_after_attempt(3)` - maximum 3 attempts total
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` - exponential backoff: 1s, 2s, 4s

**Why:** We wrap the API call (not the whole function) to retry on failures without creating multiple LangSmith traces.

---

### Step 3: Implement the API call inside a try-except block within the retry loop
- [x] Use a `for attempt in retrying:` loop with the Retrying object
- [x] Inside the loop's try block:
  - Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
  - Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
  - If successful, break out of the retry loop

**Why:** This is the core action—sending the question to Gemini with the system instruction. The retry wrapper will automatically handle exceptions and retry according to our configuration.

---

### Step 4: Extract the response text
- [x] Get the reply text using `response.text`
- [x] Handle missing text by using `getattr(response, "text", "")` or a similar safe approach to return empty string if no text

**Why:** Gemini might return a response with no text in edge cases; our contract says to return `""` in that case.

---

### Step 5: Extract the token counts
- [x] Read from `response.usage_metadata`:
  - `prompt_token_count` → maps to `input_tokens`
  - `candidates_token_count` → maps to `output_tokens`
  - `total_token_count` → maps to `total_tokens`
- [x] Build the usage_metadata dict with these three keys

**Why:** LangSmith reads these exact field names from our return value to calculate costs. We must use the real numbers from Gemini, never estimates.

---

### Step 6: Calculate duration and build return value
- [x] Calculate `duration = time.time() - start_time`
- [x] Return a dict with three keys:
  - `"reply"`: the text from step 4
  - `"usage_metadata"`: the dict from step 5
  - `"duration"`: the float from this step

**Why:** This is the contract handler.py expects—it uses reply for the UI, usage_metadata for displaying costs, and duration for the steps list.

---

### Step 7: Handle retry exhaustion
- [x] Add an except block after the retry loop to catch `Exception` (or the specific tenacity exception)
- [x] In the except block, raise `GeminiAPIError("Gemini API call failed after 3 attempts")`

**Why:** When all 3 attempts fail, we need to give up and let handler.py show a friendly message to the user.

---

## Expected Code Structure

```python
@traceable(...)
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """..."""
    start_time = time.time()
    
    # Create retry configuration
    retrying = Retrying(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=4)
    )
    
    # Try the API call with retries
    try:
        for attempt in retrying:
            with attempt:
                # Create client and make API call
                client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
                config = types.GenerateContentConfig(system_instruction=system_instruction)
                response = client.models.generate_content(
                    model=MODEL_NAME,
                    contents=message_text,
                    config=config
                )
        
        # Extract response data
        reply = getattr(response, "text", "")
        usage_metadata = {
            "input_tokens": response.usage_metadata.prompt_token_count,
            "output_tokens": response.usage_metadata.candidates_token_count,
            "total_tokens": response.usage_metadata.total_token_count
        }
        
        # Calculate duration and return
        duration = time.time() - start_time
        return {
            "reply": reply,
            "usage_metadata": usage_metadata,
            "duration": duration
        }
    
    except Exception:
        raise GeminiAPIError("Gemini API call failed after 3 attempts")
```

## Verification After Implementation

After writing the code, verify each step:
- Steps 1 & 6: Duration is measured from start to finish
- Step 2: Retry configuration uses the exact parameters specified
- Step 3: API call uses the correct method signature
- Step 4: Text extraction handles missing text
- Step 5: Token count mapping is correct
- Step 7: Error handling raises the right exception

## Notes

- **No new imports needed:** All required libraries are already imported at the top of the file
- **Preserve the decorator:** The `@traceable` line stays exactly as given
- **Keep it simple:** The implementation is straightforward—no complex error handling or logging beyond what's required
- **Trust the tests:** The test suite will verify all requirements, including retry behavior and token count accuracy
