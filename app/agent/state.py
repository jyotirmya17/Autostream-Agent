"""State schema for the LangGraph agent."""

from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    """
    Agent state containing conversation history, extracted entities, and context.
    """
    messages: Annotated[list[BaseMessage], add_messages]
    intent: str                  # "greeting" | "inquiry" | "high_intent"
    lead_data: dict              # {name, email, platform}
    lead_collection_step: str    # "none" | "name" | "email" | "platform" | "done"
    context_docs: list[str]      # retrieved RAG docs
    lead_captured: bool
