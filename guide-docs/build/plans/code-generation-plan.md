# Code Generation Plan - Module 1

## Implementation Steps for `call_gemini()` in gemini_client.py

### Step 1: Set up timing measurement
- [x] Add `start_time = time.time()` at the beginning of the function to record when the call starts

### Step 2: Create the retry wrapper function
- [x] Define an internal function `_make_call()` that will contain the actual Gemini API call
- [x] Decorate `_make_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`

### Step 3: Implement the Gemini API call inside the retry wrapper
- [x] Create Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Create config object: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [x] Return the response object from `_make_call()`

### Step 4: Call the retry wrapper and handle failures
- [x] Wrap the call to `_make_call()` in a try-except block
- [x] Catch all exceptions after retries exhaust and raise `GeminiAPIError("Gemini API call failed after 3 attempts")`

### Step 5: Extract the response data
- [x] Get reply text: `reply = response.text if hasattr(response, 'text') else ""`
- [x] Get token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

### Step 6: Calculate duration and build return dictionary
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Build and return the dictionary with keys `reply`, `usage_metadata`, and `duration`

### Step 7: Verify the implementation
- [x] Remove or comment out the existing `raise NotImplementedError(...)` line
- [x] Verify the `@traceable` decorator line above the function remains unchanged
- [x] Verify function signature and docstring remain unchanged

## Notes

**Why use an internal function with retry decorator?**
Tenacity's `@retry` decorator is cleaner than manually looping and catching exceptions. By putting it on an internal function, we can still measure the total duration including all retries from the outer function.

**Why check `hasattr(response, 'text')`?**
Based on Question 1 answer (A), we return empty string if there's no text. The `hasattr` check handles this gracefully without raising an AttributeError.

**Why catch all exceptions?**
Based on Question 2 answer (A), we retry all exceptions (network errors, API errors, timeouts) because a service desk needs high reliability. The retry decorator handles the retrying; we just need to catch whatever it throws after exhaustion.
