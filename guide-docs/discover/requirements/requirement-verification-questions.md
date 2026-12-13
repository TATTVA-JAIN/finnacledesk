# Module 3b: Requirement Verification Questions

Before writing the requirements, I need to clarify a few design choices:

## Question 1: Staff ID pattern matching
When checking for staff IDs in the guard, should the pattern match:
- A. Only the exact format `E` followed by 3 digits (E012, e012) ✓ **Recommended**
- B. `E` followed by any number of digits (E1, E0123)
- C. Any letter followed by 3 digits (A012, B012)
- D. Other (please describe)

**Why:** The task says "E012 or e012" but doesn't specify if other lengths like E1 or E01234 should also be caught. Option A matches the examples and the employees.csv format where all IDs are E + 3 digits.

[Answer]:A

## Question 2: Multiple staff IDs in one message
If a message mentions multiple other employees' IDs (e.g., "Compare E012 and E013's claims"), should the guard:
- A. Refuse if any ID other than the asker's is present ✓ **Recommended**
- B. List all the other IDs in the refusal reason
- C. Only refuse if all IDs are others (allow if the asker's ID is also mentioned)
- D. Other (please describe)

**Why:** The requirement says "names a staff ID other than the asker's", which suggests any other ID should trigger refusal. Option A is simplest and most secure.

[Answer]:A

## Question 3: Agent stop condition
When the agent reaches MAX_AI_CALLS = 4, should it:
- A. Return an empty reply ("") with the steps that happened ✓ **Recommended**
- B. Return a message like "I need more information" with the steps
- C. Return the last partial output from the model with the steps
- D. Other (please describe)

**Why:** The test expects `result["reply"]` to exist but doesn't check its value when the limit is hit. The docstring says "empty if it stopped at the limit", so option A matches the spec.

[Answer]:A

## Question 4: LangGraph state structure
For the StateGraph state dict, which fields should it track:
- A. Only: conversation (list of Contents), ai_calls (int), steps (list), tool_results (list), usage totals ✓ **Recommended**
- B. Add: reply (str) separate from conversation
- C. Add: session and asker_id
- D. Other (please describe)

**Why:** LangGraph passes state between nodes. Option A keeps what changes (conversation grows, counters increment). The final reply is extracted from the last model Content at the end, not carried in state.

[Answer]:A

## Question 5: Edge routing logic
The routing edge after the model step should go to END when:
- A. The model returned text (no tool_calls) OR ai_calls >= MAX_AI_CALLS ✓ **Recommended**
- B. Only when the model returned text (ignore the limit in the edge)
- C. The model returned text OR limit reached OR no tools were requested previously
- D. Other (please describe)

**Why:** The task says "ends after the answer or after 4 AI calls". Option A implements both conditions. The test expects the agent to stop at 4 calls even if the model keeps asking for tools.

[Answer]:A

## Question 6: Tool call error handling
If a tool call fails (raises an exception), should the agent:
- A. Pass the exception message back to the model as a tool error so it can try something else ✓ **Recommended**
- B. Stop immediately and return an error to the user
- C. Skip that tool and continue with others
- D. Other (please describe)

**Why:** The given `tool_step()` function in model_tools.py already handles exceptions by creating a step with "failed" and the error detail. Option A lets the model see what went wrong and potentially recover.

[Answer]:A

---

## Assumptions

Based on the code I've read, I'm making these assumptions unless you tell me otherwise:

1. **Staff ID format**: All employee IDs follow the pattern `E` + exactly 3 digits (E012, E017, etc.), based on employees.csv.

2. **Case insensitive matching**: The guard should catch both "E012" and "e012" as shown in the task examples.

3. **No partial matches**: "EE012" or "E012A" should not be detected as staff IDs; only the exact pattern matters.

4. **LangGraph version**: Using langgraph 1.2.16 as pinned in pyproject.toml.

5. **Tool results format**: Each tool result in the returned list is `{"name": tool_name, "data": tool_result}` to match what `_add_citations()` in handler.py expects.

6. **Steps ordering**: Steps are appended in the order they happen: AI call 1, tool call(s), AI call 2, tool call(s), etc.

7. **Given functions usage**: I'll use only the provided functions from model_tools.py (list_tools, call_model, call_tool, tool_reply, ai_step, tool_step) and not create my own wrappers.

Please confirm these assumptions or let me know what needs to change.
