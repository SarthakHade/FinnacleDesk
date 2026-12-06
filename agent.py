"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, START, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    steps: list[dict]
    reply: str
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]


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
    
    # Define the model step inside answer() so it can access session via closure
    async def model_step(state: AgentState) -> AgentState:
        """Call the model and update state with its response."""
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        # Append the model's Content to conversation
        state["conversation"].append(result["content"])
        
        # Update counters
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Add AI step to steps
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # If model returned text (not just tool calls), save it as reply
        if result["text"]:
            state["reply"] = result["text"]
        
        return state
    
    # Define the tool step inside answer() so it can access session and asker_id
    async def tool_step_node(state: AgentState) -> AgentState:
        """Call the requested tools and update state with results."""
        # Get the last message (model's response with tool calls)
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        calls_and_results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, dict(call.args), asker_id)
            except Exception as e:
                result = e
            
            elapsed = time.time() - start
            
            # Store for tool_reply
            calls_and_results.append((call, result))
            
            # Add to tool_results (only non-errors for the return dict)
            state["tool_results"].append({"name": call.name, "data": result})
            
            # Add tool step to steps
            state["steps"].append(tool_step(call.name, result, elapsed))
        
        # Build the tool reply message and append to conversation
        tool_reply_msg = tool_reply(calls_and_results)
        state["conversation"].append(tool_reply_msg)
        
        return state
    
    # Define the routing edge
    def routing_edge(state: AgentState) -> str:
        """Decide where to go next: tools, or end."""
        # Stop if we've hit the limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message has tool calls
        last_message = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts)
        
        if has_tool_calls:
            return "tools"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step_node)
    
    # Add edges
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", routing_edge, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Compile
    compiled = graph.compile()
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "reply": "",
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Run the graph
    final_state = await compiled.ainvoke(initial_state)
    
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
