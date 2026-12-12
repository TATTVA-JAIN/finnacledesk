# Requirements Verification Questions - Module 1

## Question 1: Response text handling
When Gemini returns a response, what should `call_gemini()` return if the response has no text (empty or missing)?

**Options:**
A. Return an empty string `""`  
B. Return a default message like "No response"  
C. Raise a `GeminiAPIError`  
D. Other (please describe)

**Recommended:** A - Return an empty string `""`  
**Why:** The docstring says `reply: the answer's text ("" if there is none)`, and `handler.py` can handle an empty reply gracefully.

**[Answer]:** A

---

## Question 2: What exceptions should trigger a retry?
When calling Gemini, which errors should we retry (up to 3 attempts)?

**Options:**
A. All exceptions (network errors, API errors, timeouts, etc.)  
B. Only specific transient errors like 503 (overloaded), 429 (rate limit), or network timeouts  
C. Only RuntimeError (as shown in the test)  
D. Other (please describe)

**Recommended:** A - All exceptions  
**Why:** The test shows `RuntimeError("503 The model is overloaded")`, but real network calls can fail in many ways (timeouts, connection errors, temporary API issues). Retrying all exceptions is simpler and more robust for a service desk that needs high reliability.

**[Answer]:** A

---

## Question 3: Retry wait times
The requirement says "waiting a little longer each time" with tenacity's `wait_exponential(multiplier=1, min=1, max=4)`. Should I use exactly these parameters?

**Options:**
A. Yes, use exactly `multiplier=1, min=1, max=4` (waits: 1s, 2s, 4s)  
B. Different parameters that also grow exponentially  
C. Other (please describe)

**Recommended:** A - Use exactly `multiplier=1, min=1, max=4`  
**Why:** The rules explicitly mention these parameters as an example, and they provide reasonable wait times (1 second, 2 seconds, 4 seconds) for API retries.

**[Answer]:** A 

---

## Question 4: Error message in GeminiAPIError
After 3 failed attempts, what message should the `GeminiAPIError` contain?

**Options:**
A. A generic message like "Gemini API call failed after 3 attempts"  
B. Include details from the last exception that occurred  
C. Just pass through the original exception message  
D. Other (please describe)

**Recommended:** A - A generic message  
**Why:** The rules say "raise GeminiAPIError with a short message" and `handler.py` turns it into a friendly user-facing message, so we don't need technical details in the exception.

**[Answer]:** A 

---

## Question 5: Timing measurement
The duration should include retry waits. Should we:

**Options:**
A. Measure wall-clock time from start to finish of the entire function (including all retries)  
B. Measure only the time spent in actual API calls, excluding retry waits  
C. Other (please describe)

**Recommended:** A - Measure wall-clock time from start to finish  
**Why:** The docstring says "the seconds the call took, including any retries", which clearly means the total time the employee waits for an answer.

**[Answer]:** A 

---

## Question 6: Reading usage_metadata
The response from `generate_content()` has `usage_metadata` with `prompt_token_count`, `candidates_token_count`, and `total_token_count`. Should I validate these exist before reading them?

**Options:**
A. Read them directly, assuming Gemini always provides them  
B. Add defensive checks and use 0 if any are missing  
C. Raise GeminiAPIError if they're missing  
D. Other (please describe)

**Recommended:** A - Read them directly  
**Why:** Google's Gemini API reliably provides these fields, the tests assume they exist, and adding defensive code for a situation that won't happen adds complexity without value.

**[Answer]:** A 

---

## Assumptions

1. **API key validation:** I assume we don't need to validate that the API key exists or has the right format - if it's missing or wrong, the Gemini call will fail and we'll retry, then raise `GeminiAPIError` after 3 attempts.

2. **Config object:** I assume `types.GenerateContentConfig(system_instruction=system_instruction)` is the complete config we need - no other parameters like temperature, max_tokens, etc. are required for Module 1.

3. **Model name:** I assume `MODEL_NAME = "gemini-3.5-flash-lite"` is correct as given, even though I should verify it exists - but the rules say to keep it as is.

4. **Return dictionary structure:** I assume the exact keys expected are `reply`, `usage_metadata`, and `duration` based on the docstring and how `handler.py` uses them.

5. **LangSmith tracing:** I assume the `@traceable` decorator will automatically capture the returned dictionary's `usage_metadata` for cost calculation - I don't need to do anything special beyond returning the right structure.

Please fill in your answers above, and let me know if any of my assumptions are incorrect!
