# Module 3b Code Generation Plan

# Module 3b Code Generation Plan

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regex matching
- [x] Define the staff ID pattern: `\bE\d{3}\b` (word boundary, E, 3 digits, word boundary)
- [x] Use `re.findall()` with `re.IGNORECASE` to find all staff IDs in the text
- [x] Convert asker_id to uppercase for consistent comparison
- [x] Check if any found ID (uppercased) is different from the asker's ID
- [x] Return `{"title": "...", "reason": "..."}` if another ID is found, else return None
- [x] Write clear user-facing messages in the refusal (not technical jargon)

**Why this order:** The guard is simpler and needs to work before the agent runs. We can verify it independently with the guard tests.

## Step 2: Set up imports and constants in agent.py
- [x] Import necessary types: `TypedDict` from `typing`, `StateGraph`, `END` from `langgraph.graph`
- [x] Import `types` from `google.genai` for Content objects
- [x] Import `ClientSession` from `mcp`
- [x] Import all helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Keep the existing `MAX_AI_CALLS = 4` constant

**Why this order:** Set up all dependencies before defining the state and graph structure.

## Step 3: Define the State TypedDict in agent.py
- [x] Create `AgentState` TypedDict with fields:
  - `conversation`: list of Content objects (the growing conversation with Gemini)
  - `ai_calls`: int (count of AI calls made so far)
  - `steps`: list of dicts (the "What I did" steps in order)
  - `tool_results`: list of dicts (each is `{"name": str, "data": Any}`)
  - `input_tokens`, `output_tokens`, `total_tokens`: int (accumulated across AI calls)
  - `session`: ClientSession (the MCP session, passed through but not modified)
  - `asker_id`: str (who is asking, passed through for tool calls)

**Why this structure:** LangGraph passes state between nodes. These fields hold everything that changes during the agent loop. Session and asker_id are passed through so nodes can use them.

## Step 4: Implement model_step node in agent.py
- [x] Define async function `model_step(state: AgentState) -> AgentState`
- [x] Get the tools list once: `tools = await list_tools(state["session"])`
- [x] Call the model: `result = await call_model(state["conversation"], tools)`
- [x] Append the model's Content to conversation: `state["conversation"].append(result["content"])`
- [x] Increment AI call counter: `state["ai_calls"] += 1`
- [x] Add an AI step: `state["steps"].append(ai_step(state["ai_calls"], result))`
- [x] Accumulate tokens: add result's usage_metadata to the state's token counts
- [x] Return the updated state

**Why async:** The model call is async, so the node must be async. LangGraph handles async nodes automatically.

## Step 5: Implement tool_step node in agent.py
- [x] Define async function `tool_step(state: AgentState) -> AgentState`
- [x] Get the tool_calls from the last Content in conversation
- [x] For each tool call:
  - Try to call the tool: `result = await call_tool(state["session"], call.name, call.args, state["asker_id"])`
  - If it succeeds, add `{"name": call.name, "data": result}` to tool_results
  - If it raises an exception, capture it as the result (the error will be passed to the model)
  - Append a tool_step: `state["steps"].append(tool_step(call.name, result, seconds))`
  - Track time for each call
- [x] Create the tool_reply Content: `reply_content = tool_reply(calls_and_results)`
- [x] Append the reply_content to conversation
- [x] Return the updated state

**Why this structure:** Each tool call gets its own step. Errors are captured and passed to the model so it can try something else. The tool_reply bundles all results into one message for Gemini.

## Step 6: Implement routing_edge function in agent.py
- [x] Define function `routing_edge(state: AgentState) -> str`
- [x] Get the last Content from conversation
- [x] Check if it has tool_calls
- [x] If no tool_calls OR ai_calls >= MAX_AI_CALLS, return END
- [x] Otherwise return "tool_step"

**Why this logic:** This implements the two stop conditions: model answered with text, or we hit the 4-call limit. The edge only decides where to go; it doesn't change state.

## Step 7: Build and invoke the StateGraph in agent.answer()
- [x] Define async function `answer(session: ClientSession, text: str, asker_id: str) -> dict`
- [x] Get the tools list: `tools = await list_tools(session)`
- [x] Initialize the state dict with:
  - conversation: `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - ai_calls: 0
  - steps: []
  - tool_results: []
  - input_tokens, output_tokens, total_tokens: 0
  - session: session
  - asker_id: asker_id
- [x] Create the graph: `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", routing_edge)`
- [x] Add edge from tool_step back to model_step: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(state)`
- [x] Extract the reply: find the last Content with text in final_state["conversation"]
- [x] Return the dict with reply, steps, ai_calls, tokens, and tool_results

**Why this structure:** This is the standard LangGraph pattern: nodes do the work, edges route between them. The graph runs until it hits END, then we extract the results from the final state.

## Step 8: Verify with tests
- [x] Run `uv run pytest tests/test_module3b.py -v` - all tests should pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
- [x] Run `uv run check.py` - all checks should pass

**Why last:** We write all code first, then verify everything works together. If tests fail, debug and fix before moving on.
