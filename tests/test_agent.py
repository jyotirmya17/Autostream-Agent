"""Tests for the LangGraph agent."""

from app.agent.state import AgentState
from app.agent.nodes import route_after_intent

def test_route_after_intent_greeting():
    """Test routing logic for greeting intent."""
    state = {"intent": "greeting"}
    assert route_after_intent(state) == "generate_response"

def test_route_after_intent_inquiry():
    """Test routing logic for inquiry intent."""
    state = {"intent": "inquiry"}
    assert route_after_intent(state) == "retrieve_context"

def test_route_after_intent_high_intent():
    """Test routing logic for high_intent intent."""
    state = {"intent": "high_intent"}
    assert route_after_intent(state) == "collect_lead_info"
