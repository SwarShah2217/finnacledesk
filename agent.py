"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    reply: str
    session: ClientSession
    asker_id: str
    last_tool_calls: list  # Store tool calls from the last model response


async def model_step(state: State) -> State:
    """Call the AI model, update counters, and append the AI step."""
    tools = await list_tools(state["session"])
    result = await call_model(state["conversation"], tools)
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Update token counters
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Append the AI step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Append the model's Content to conversation (Gemini's own reply)
    state["conversation"].append(result["content"])
    
    # Update reply if the model returned text
    if result["text"]:
        state["reply"] = result["text"]
    
    # Store tool calls for the routing edge
    state["last_tool_calls"] = result["tool_calls"]
    
    return state


async def run_tools(state: State) -> State:
    """Call the requested tools and append tool steps."""
    tool_calls = state["last_tool_calls"]
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        # Append the tool step (using the helper from model_tools)
        state["steps"].append(tool_step(call.name, result, seconds))
        
        # Collect the tool result
        state["tool_results"].append({"name": call.name, "data": result})
        
        # Store for tool_reply
        calls_and_results.append((call, result))
    
    # Create the tool reply message and append to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def should_continue(state: State) -> str:
    """Decide whether to call tools or end."""
    # Stop if we've hit the max AI calls limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return "end"
    
    # Stop if the model didn't ask for tools
    if not state["last_tool_calls"]:
        return "end"
    
    # Continue to tools
    return "tools"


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
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model", model_step)
    graph.add_node("tools", run_tools)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})
    graph.add_edge("tools", "model")
    compiled_graph = graph.compile()
    
    # Initialize state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
        "session": session,
        "asker_id": asker_id,
        "last_tool_calls": [],
    }
    
    # Invoke the graph
    final_state = await compiled_graph.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
