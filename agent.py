"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State passed between LangGraph nodes."""
    conversation: list[types.Content]  # the growing conversation with Gemini
    ai_calls: int  # count of AI calls made so far
    steps: list[dict]  # the "What I did" steps in order
    tool_results: list[dict]  # each is {"name": str, "data": Any}
    input_tokens: int  # accumulated across AI calls
    output_tokens: int  # accumulated across AI calls
    total_tokens: int  # accumulated across AI calls
    session: ClientSession  # MCP session, passed through
    asker_id: str  # who is asking, passed through for tool calls


async def model_step(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation and tools."""
    # Get the available tools from the MCP server
    tools = await list_tools(state["session"])
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Update state: append the model's Content to conversation
    state["conversation"].append(result["content"])
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Add an AI step to the steps list
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Accumulate token usage
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    return state


async def tool_step(state: AgentState) -> AgentState:
    """Execute the tools the model requested."""
    # Get the tool calls from the last Content in the conversation
    last_content = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_content.parts if part.function_call]
    
    # Execute each tool call and collect results
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            # Call the tool through MCP
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            # Add to tool_results list for the final return value
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as e:
            # Capture the error to pass to the model
            result = e
        
        seconds = round(time.time() - start, 2)
        
        # Add a tool step to the steps list
        state["steps"].append(make_tool_step(call.name, result, seconds))
        
        # Collect for the tool_reply
        calls_and_results.append((call, result))
    
    # Create the tool reply Content and append to conversation
    reply_content = tool_reply(calls_and_results)
    state["conversation"].append(reply_content)
    
    return state


def routing_edge(state: AgentState) -> str:
    """Decide where to go after the model step: tool_step or END."""
    # Get the last Content from the model
    last_content = state["conversation"][-1]
    
    # Check if it has tool calls
    has_tool_calls = any(part.function_call for part in last_content.parts)
    
    # Stop if: model returned text (no tool calls) OR we hit the max AI calls
    if not has_tool_calls or state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Otherwise, go execute the tools
    return "tool_step"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Initialize the state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "session": session,
        "asker_id": asker_id,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    
    # Set entry point
    graph.set_entry_point("model_step")
    
    # Add edges
    graph.add_conditional_edges("model_step", routing_edge)
    graph.add_edge("tool_step", "model_step")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Extract the reply from the last Content that has text
    reply = ""
    for content in reversed(final_state["conversation"]):
        if content.role == "model":
            for part in content.parts:
                if part.text and not part.thought:
                    reply = part.text.strip()
                    break
            if reply:
                break
    
    # Return the result
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
