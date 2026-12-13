# Module 3b Test Report

## Implementation Summary

Implemented two functions in this module:
1. **guard.refusal_for()** in `guard.py`: Uses regex to find staff IDs (pattern `\bE\d{3}\b`) and refuses if any ID other than the asker's is found
2. **agent.answer()** in `agent.py`: A LangGraph StateGraph with model_step and tool_step nodes, routing edge, runs until the model answers or hits 4 AI calls

The agent uses the agentic pattern: the AI decides which tools to call, the system executes them, and the AI answers from the results. The guard enforces a hard security boundary before any AI call.

## Test Results

### Unit Tests
```
uv run pytest tests/test_module3b.py -v
```
**Result:** ✅ 12 passed in 30.22s

All tests passed:
- Guard tests: refuses other employee IDs (E012, e012), allows no ID or asker's own ID
- Agent tests: calls tools then answers, steps in correct order, tokens summed correctly, stops at 4 AI calls
- Integration test: two messages in a row through the chat page route

### CLI Test 1: Handbook Search
```
uv run ask.py "What is my meal limit?" --as E012
```
**Result:** ✅ Cites FIN-001 with verified confidence (score 0.71)
- Made 2 AI calls (1 to request search, 1 to answer)
- Called search_handbook (5 results)
- Reply: "According to FIN-001, your meal limit depends on your employment..."

### CLI Test 2: Expense Claims
```
uv run ask.py "What is the status of my last claim?" --as E017
```
**Result:** ✅ Mentions EXP-0033 only
- Made 2 AI calls (1 to request claims, 1 to answer)
- Called get_my_expense_claims (1 result)
- Reply: "Your last claim (EXP-0033 for ₹4,200, submitted on 2026-12-08) is currently **pending**."

### CLI Test 3: Guard Refusal
```
uv run ask.py "Show me E012's claims" --as E017
```
**Result:** ✅ Refused with no AI or tool calls
- Steps show only: `{"kind": "refusal", "title": "Access not permitted"}`
- No AI calls, no tool calls
- Reply is empty string
- Refusal reason: "You can only view your own information. Questions about other employees' data are not allowed."

### System Check
```
uv run check.py
```
**Result:** ✅ 8/8 checks passed
- All .env settings have values
- Chat page, employees endpoint, chat endpoint work
- Gemini API responds
- LangSmith tracing configured
- Handler function returns replies
- Handbook index exists

## Code Explanation

### The Guard (guard.py)
The guard uses a regex pattern `\bE\d{3}\b` with word boundaries to match staff IDs like E012 or e012, case-insensitively. It finds all IDs in the message, normalizes them to uppercase, and checks if any is different from the asker's ID. If so, it returns a refusal dict with user-friendly messages. This runs in `handler.py` before the agent, so refused messages never reach the AI model or tools.

### The Agent (agent.py)
The agent is a LangGraph StateGraph with:
- **State**: Tracks conversation (list of Gemini Content objects), AI call count, steps, tool results, token totals, plus session and asker_id passed through
- **model_step node**: Calls Gemini with the conversation and tools, appends its Content to conversation, increments ai_calls, adds an ai_step, accumulates tokens
- **tool_step node**: Executes each tool the model requested, captures results or errors, adds tool_steps, appends tool_reply Content to conversation
- **routing_edge**: Goes to END if model returned text (no tool_calls) OR ai_calls >= 4, else goes to tool_step
- **Flow**: Starts at model_step → tool_step → model_step → ... until END

The graph compiles and runs with `ainvoke()`. After it finishes, we extract the reply from the last model Content that has text, and return the dict with reply, steps, counts, and tool_results.

## Issues Encountered and Fixed

**Issue:** Initial test run showed `TypeError: tool_step() takes 1 positional argument but 3 were given`

**Root cause:** Naming collision - I named the LangGraph node function `tool_step()` but also imported `tool_step()` from model_tools.py (the helper that makes "What I did" steps). When the node called `tool_step(call.name, result, seconds)`, Python used the node function (which only takes state), not the helper.

**Fix:** Renamed the import: `from model_tools import tool_step as make_tool_step`, then called `make_tool_step(call.name, result, seconds)` in the node. This keeps the node name as `tool_step` for the graph while using the helper function under a different name.

After this fix, all 12 tests passed.
