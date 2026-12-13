# Module 3b Requirements: The Guard and the Agent

## Goal
Add two security-critical pieces to FinnacleDesk: a guard that blocks questions about other employees' data before they reach the AI, and an agent loop where the AI model decides which tools to call, the system executes them, and the model answers from the results. This creates an agentic system with hard guardrails that cannot be bypassed through prompt manipulation.

## Functional Requirements

### FR1: Guard - Staff ID Detection
The guard must identify employee ID patterns (letter E followed by exactly 3 digits) in the user's message, case-insensitively.
- **Pattern**: `E` + 3 digits (e.g., E012, e012)
- **Matching**: Word boundaries only (not "EE012" or "E012A")
- **Case handling**: Both uppercase (E012) and lowercase (e012) are detected

**Test**: `guard.refusal_for("Show me E012's claims", "E017")` detects E012; `guard.refusal_for("show me e012's claims", "E017")` also detects it.

### FR2: Guard - Refusal Logic
When a message names any staff ID other than the asker's own ID, the guard returns a refusal dict with a title and reason. Otherwise it returns None.
- **Refuse**: Message contains any staff ID ≠ asker's ID
- **Allow**: Message contains no staff ID, or only the asker's own ID
- **Multiple IDs**: Refuse if any other employee's ID appears, even if the asker's ID is also mentioned

**Test**: `guard.refusal_for("Show me E012's claims", "E017")` returns `{"title": "...", "reason": "..."}` because E012 ≠ E017. `guard.refusal_for("What is my meal limit?", "E012")` returns None (no ID mentioned). `guard.refusal_for("Show me E017's claims", "E017")` returns None (asker's own ID).

### FR3: Agent - Model Step
The model step calls Gemini through `model_tools.call_model()` with the conversation and available tools. It appends the model's Content to the conversation, increments the AI call counter, adds an ai_step to the steps list, and accumulates token usage.
- **Input**: Current conversation (list of Content objects), available tools
- **Output**: Model's Content (with text or tool_calls), usage metadata
- **State update**: Append Content to conversation, increment ai_calls, append ai_step, add tokens to totals

**Test**: After the model step, `state["ai_calls"]` increments by 1, `state["conversation"]` has one more Content, and `state["steps"]` has a new entry with `kind="ai"`.

### FR4: Agent - Tool Step
The tool step calls each tool the model requested through `model_tools.call_tool()`, passing the asker_id. It collects results (or exceptions if a tool fails), appends a tool_step for each call, and sends all results back to the model as one tool_reply Content.
- **Input**: Tool calls from the model's last Content
- **Execution**: Call each tool with `call_tool(session, name, arguments, asker_id)`
- **Error handling**: If a tool raises an exception, capture it and pass it to the model as an error (don't stop the agent)
- **State update**: Append tool results to tool_results list, append a tool_step for each call, append tool_reply Content to conversation

**Test**: After the tool step with one tool call, `state["tool_results"]` has one entry like `{"name": "get_my_expense_claims", "data": [...]}`, and `state["conversation"]` has a tool_reply Content.

### FR5: Agent - Routing Edge
The routing edge after the model step decides where to go next. It goes to END if the model returned text (no tool_calls) OR if ai_calls has reached MAX_AI_CALLS (4). Otherwise it goes to the tool step.
- **END conditions**: Model returned text with no tool_calls, OR ai_calls >= 4
- **Continue condition**: Model asked for tools AND ai_calls < 4

**Test**: An agent with a model that asks for tools 100 times stops after exactly 4 AI calls. An agent with a model that returns text after 1 tool call makes 2 AI calls total (1 to request tool, 1 to answer).

### FR6: Agent - Return Value
The agent returns a dict with the final reply text, the steps in order, AI call and token counts, and the tool results.
- **reply**: Text from the last model Content that had text ("" if stopped at limit without an answer)
- **steps**: List of step dicts in the order they happened (ai, tool, ai, tool, ai...)
- **ai_calls, input_tokens, output_tokens, total_tokens**: Summed across all AI calls
- **tool_results**: List of `{"name": tool_name, "data": tool_data}` for each tool that ran

**Test**: `result = agent.answer(session, "What is my meal limit?", "E012")` returns a dict where `result["reply"]` has the answer, `result["steps"]` has entries in order, `result["ai_calls"] == 2`, and `result["tool_results"]` has one search_handbook result.

## Guardrails (Hard Constraints in Code)

### G1: No Cross-Employee Data Access
A message asking about another employee's staff ID is refused before any AI call or tool call. The refusal check runs in `handler.py` before `agent.answer()` is called, ensuring the message never reaches the model or the MCP tools.
- **Enforcement**: `guard.refusal_for()` is called in `handler.handle()` before the agent runs
- **Result**: If a refusal dict is returned, handler creates a refusal response with one refusal step, no AI calls, no tool calls

**Test**: `handler.handle({"text": "Show me E012's claims"}, {"employee_id": "E017"})` returns a response with `refusal` set, `steps` containing only one step with `kind="refusal"`, and no AI or tool steps.

### G2: Maximum AI Calls per Message
The agent stops after at most 4 AI calls for one message, preventing a confused or malicious model from looping indefinitely and incurring unbounded cost.
- **Enforcement**: The routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` and routes to END
- **Result**: Even if the model keeps requesting tools, the agent stops after the 4th AI call

**Test**: An agent with a fake model that requests tools 100 times makes exactly 4 AI calls and then stops, returning whatever state it has (possibly with an empty reply).

## How Requirements Will Be Tested

1. **Unit tests** (`tests/test_module3b.py`):
   - `test_the_guard_refuses_another_employees_id`: Verifies FR2, G1 (guard refuses E012 when asker is E017)
   - `test_the_guard_lets_through_no_id_or_the_askers_own`: Verifies FR2 (guard allows when no ID or asker's own ID)
   - `test_a_refused_message_makes_no_ai_call_and_no_tool_call`: Verifies G1 (refusal blocks AI and tools)
   - `test_the_agent_calls_the_tool_then_answers`: Verifies FR3, FR4, FR6 (agent calls tool, then answers)
   - `test_the_steps_are_in_the_order_they_happened`: Verifies FR6 (steps in order: ai, tool, ai)
   - `test_the_tokens_are_added_up`: Verifies FR6 (token counts summed correctly)
   - `test_the_agent_stops_after_four_ai_calls`: Verifies G2 (stops at 4 calls)
   - `test_two_messages_in_a_row_through_the_chat_page`: Verifies the agent works through the HTTP route with multiple messages

2. **CLI tests** (success criteria):
   - `uv run ask.py "What is my meal limit?" --as E012`: Verifies FR3-FR6 (agent searches handbook and cites FIN-001)
   - `uv run ask.py "What is the status of my last claim?" --as E017`: Verifies FR3-FR6 (agent fetches E017's claims and mentions EXP-0033)
   - `uv run ask.py "Show me E012's claims" --as E017`: Verifies FR1, FR2, G1 (guard refuses before any AI or tool call)

3. **System check** (`uv run check.py`): Verifies the system still works end-to-end with the new guard and agent.
