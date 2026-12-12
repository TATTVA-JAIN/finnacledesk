# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (MODIFY)
Fill the body of `call_gemini(message_text, system_instruction)` function.

**What changes:**
- Replace the `raise NotImplementedError(...)` with the implementation
- Add a retry decorator using tenacity's `@retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Create Gemini client with API key from environment
- Call `generate_content()` with the message, model, and system instruction
- Extract the reply text and token counts from the response
- Measure total duration including retries
- Return dictionary with `reply`, `usage_metadata`, and `duration`
- Wrap retry logic to catch all exceptions after 3 attempts and raise `GeminiAPIError`

**What stays unchanged:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line above the function
- The function signature and docstring

## Tests to Write

No new tests needed. The existing `tests/test_module1.py` is locked and contains all required tests:
- Returns the answer text
- Returns real token counts from response
- Sends correct model, message, and system instruction
- Reports call duration
- Retries on failure
- Gives up after 3 attempts with GeminiAPIError
- Live test with real Gemini API (runs only when RUN_LIVE=1)

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` (all tests except live should pass)
2. **Live test via CLI:** `uv run ask.py "What is FinnacleDesk?" --as E012` (should print reply with real token counts > 0)
3. **Setup check:** `uv run check.py` (all checks should pass)

## What We Will NOT Do

- Change any other files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`)
- Add logging beyond what already exists
- Add input validation for message_text or system_instruction (the caller handles that)
- Add error handling for missing API key (let it fail naturally and retry, then raise GeminiAPIError)
- Configure additional Gemini parameters like temperature or max_tokens (Module 1 uses defaults)
- Add conversation history handling (that's for a later module)
- Add image handling (handler.py already rejects images for Module 1)

## Work Units

This is a single unit of work: implement `call_gemini()` function body in `gemini_client.py`.

**Order of implementation:**
1. Write the function implementation
2. Run tests and verify all pass
3. Test with real Gemini API via ask.py
4. Run check.py to validate setup
