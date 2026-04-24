"""LangGraph setup for the AutoStream agent."""

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from app.agent.state import AgentState
from app.agent.nodes import (
    classify_intent,
    retrieve_context,
    collect_lead_info,
    capture_lead,
    generate_response,
    route_after_intent
)

def create_graph():
    """Build and compile the StateGraph."""
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("classify_intent", classify_intent)
    workflow.add_node("retrieve_context", retrieve_context)
    workflow.add_node("collect_lead_info", collect_lead_info)
    workflow.add_node("capture_lead", capture_lead)
    workflow.add_node("generate_response", generate_response)
    
    # Add edges
    workflow.add_edge(START, "classify_intent")
    
    # Conditional edge from classify_intent
    workflow.add_conditional_edges(
        "classify_intent",
        route_after_intent,
        {
            "generate_response": "generate_response",
            "retrieve_context": "retrieve_context",
            "collect_lead_info": "collect_lead_info"
        }
    )
    
    workflow.add_edge("retrieve_context", "generate_response")
    
    # Conditional logic for lead capture
    def route_after_collect(state: AgentState) -> str:
        if state.get("lead_collection_step") == "done":
            return "capture_lead"
        return "generate_response"
        
    workflow.add_conditional_edges(
        "collect_lead_info",
        route_after_collect,
        {
            "capture_lead": "capture_lead",
            "generate_response": "generate_response"
        }
    )
    
    workflow.add_edge("capture_lead", "generate_response")
    workflow.add_edge("generate_response", END)
    
    # Compile with memory
    memory = MemorySaver()
    app = workflow.compile(checkpointer=memory)
    return app

# Expose compiled graph
graph = create_graph()
