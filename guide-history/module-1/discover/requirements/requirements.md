# Requirements - Module 1: The Gemini Call

## Goal
Enable FinnacleDesk to answer employee questions reliably by implementing `call_gemini()` to communicate with Google's Gemini API, retry when the service is busy, and report accurate token usage for cost tracking.

## Functional Requirements

### FR1: Call Gemini API
`call_gemini(message_text, system_instruction)` must call Google's Gemini API using:
- `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`

**Test:** Test suite validates the correct model name, message content, and system instruction are passed to the API.

### FR2: Return Gemini's answer
The function must return a dictionary with:
- `reply`: the text of Gemini's answer (empty string `""` if no text in response)
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, and `total_tokens` read from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: the total seconds the call took, including any retries

**Test:** Test suite verifies the reply text matches what Gemini returned, and token counts are real numbers from the response (never estimated or invented).

### FR3: Retry on failure
If a call to Gemini fails with any exception, retry automatically:
- Maximum 3 attempts total (not 3 retries after the first attempt)
- Wait time grows exponentially: use tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` (waits approximately 1s, 2s, 4s between attempts)
- If all 3 attempts fail, raise `GeminiAPIError` with message "Gemini API call failed after 3 attempts"

**Test:** Test suite verifies that one transient failure results in exactly 2 calls (first fails, second succeeds), and three failures result in exactly 3 calls followed by `GeminiAPIError`.

## Guardrails

### GR1: Protect the API key
The Gemini API key is read from the `GEMINI_API_KEY` environment variable (loaded from `.env` by the existing `load_dotenv()` call). The key must never be:
- Printed to console or logs
- Written to any file
- Exposed in error messages
- Committed to git

**Enforcement:** Code reads the key only via `os.getenv("GEMINI_API_KEY")` and passes it directly to the Gemini client. The pre-commit check scans staged files for key patterns before allowing commits.

**Test:** Manual verification that no API key appears in staged files using: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`

### GR2: Report real usage data
Token counts must be read directly from Gemini's `usage_metadata` in every successful response. Never estimate, calculate, or invent token counts.

**Enforcement:** Code reads `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response object without modification. The `@traceable` decorator sends these counts to LangSmith for accurate cost tracking.

**Test:** Test suite verifies returned token counts exactly match the values in the mocked response's `usage_metadata`.

### GR3: Preserve existing integrations
The `@traceable` decorator above `call_gemini()` must remain unchanged so LangSmith continues to track each call with its tokens and cost. All library versions in `pyproject.toml` must remain unchanged.

**Enforcement:** Only the function body of `call_gemini()` changes. The `@traceable` line, imports, `MODEL_NAME`, and `GeminiAPIError` class definition stay as given.

**Test:** Visual inspection that the `@traceable` line and library versions are unchanged. Test suite passes with the modified function.
