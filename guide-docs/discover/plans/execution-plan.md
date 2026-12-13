# Module 3b Execution Plan

## Files to Change

### 1. `guard.py`
**What changes:** Implement `refusal_for(text, asker_id)` function.
**Why:** This is the first guardrail - it blocks questions about other employees before any AI call.
**How:** Use regex to find all staff IDs (pattern `\bE\d{3}\b`, case-insensitive), check if any ID ≠ asker_id, return refusal dict or None.

### 2. `agent.py`
**What changes:** Implement `answer(session, text, asker_id)` function as a LangGraph StateGraph.
**Why:** This is the agentic loop where the AI decides which tools to call and answers from the results.
**How:** 
- Define a state TypedDict with conversation, ai_calls, steps, tool_results, and usage totals
- Create model_step node: calls `call_model()`, appends to conversation, increments counters
- Create tool_step node: calls `call_tool()` for each request, appends results and tool_reply to conversation
- Create routing edge: goes to END if model returned text or ai_calls >= 4, else to tool_step
- Build and compile the graph, invoke it, extract and return the result

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` already has all the tests:
- Guard tests: refuses other employee IDs, allows no ID or asker's own
- Agent tests: calls tools then answers, steps in order, tokens summed, stops at 4 calls
- Integration test: two messages through the chat page route

## Tests to Run

1. `uv run pytest tests/test_module3b.py` - all unit and integration tests
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
5. `uv run check.py` - full system verification

## What We Will Not Do

As stated in the module prompt, we are NOT building:
- Conversation memory across multiple messages
- Questions back to the user for clarification
- A YAML allow-list for approved employee pairs
- Any changes to the given files (mcp_runtime.py, model_tools.py, handler.py, tests/test_module3b.py)

These features exist in the full production build but are out of scope for this learning module.

## Order of Work

1. **Guard first** (`guard.py`): Simple regex check, easy to verify in isolation
2. **Agent second** (`agent.py`): The LangGraph implementation, more complex but uses the given helper functions
3. **Test everything**: Run all tests to verify both pieces work together

This order ensures the security layer (guard) is in place before we build the agent, matching how the system is meant to work.
