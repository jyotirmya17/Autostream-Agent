"""Nodes for the LangGraph agent."""

import os
from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from app.agent.state import AgentState
from app.utils.intent import IntentClassification
from app.rag.retriever import get_retriever
from app.agent.prompts import SYSTEM_PROMPT
from app.tools.lead_capture import mock_lead_capture

llm = ChatGroq(model="llama-3.1-8b-instant", groq_api_key=os.getenv("GROQ_API_KEY"))

def classify_intent(state: AgentState) -> dict:
    """Classify the intent of the user's latest message."""
    messages = state.get("messages", [])
    if not messages:
        return {"intent": "greeting"}
        
    last_message = messages[-1].content
    structured_llm = llm.with_structured_output(IntentClassification)
    
    prompt = f"Classify the intent of this message: '{last_message}'"
    try:
        result = structured_llm.invoke(prompt)
        intent = result.intent
    except Exception:
        intent = "inquiry" # fallback
        
    return {"intent": intent}

def retrieve_context(state: AgentState) -> dict:
    """Retrieve relevant documents from the vector store based on the latest message."""
    messages = state.get("messages", [])
    if not messages:
        return {"context_docs": []}
        
    last_message = messages[-1].content
    retriever = get_retriever()
    
    try:
        docs = retriever.invoke(last_message)
        doc_contents = [doc.page_content for doc in docs]
    except Exception:
        doc_contents = []
        
    return {"context_docs": doc_contents}

def collect_lead_info(state: AgentState) -> dict:
    """Determine which lead info is missing and update the collection step."""
    lead_data = state.get("lead_data", {})
    step = state.get("lead_collection_step", "none")
    messages = state.get("messages", [])
    last_message = messages[-1].content if messages else ""
    
    if step == "name":
        lead_data["name"] = last_message
        step = "email"
    elif step == "email":
        lead_data["email"] = last_message
        step = "platform"
    elif step == "platform":
        lead_data["platform"] = last_message
        step = "done"
    elif step in ["none", ""]:
        step = "name"
        
    return {"lead_collection_step": step, "lead_data": lead_data}

def capture_lead(state: AgentState) -> dict:
    """Capture the lead if all info is present."""
    lead_data = state.get("lead_data", {})
    
    if state.get("lead_collection_step") == "done" and not state.get("lead_captured"):
        try:
            mock_lead_capture(
                name=lead_data.get("name", ""),
                email=lead_data.get("email", ""),
                platform=lead_data.get("platform", "")
            )
            return {"lead_captured": True}
        except Exception as e:
            print(f"Error capturing lead: {e}")
            
    return {}

def generate_response(state: AgentState) -> dict:
    """Generate the final response using LLM."""
    messages = state.get("messages", [])
    context_docs = state.get("context_docs", [])
    step = state.get("lead_collection_step", "none")
    
    context_str = "\n".join(context_docs) if context_docs else "No specific context available."
    
    sys_msg = SystemMessage(
        content=SYSTEM_PROMPT.format(
            context=context_str,
            lead_collection_step=step
        )
    )
    
    response = llm.invoke([sys_msg] + messages)
    return {"messages": [response]}

def route_after_intent(state: AgentState) -> str:
    """Route based on classified intent."""
    intent = state.get("intent", "greeting")
    if intent == "greeting":
        return "generate_response"
    elif intent == "inquiry":
        return "retrieve_context"
    elif intent == "high_intent":
        return "collect_lead_info"
    return "generate_response"
