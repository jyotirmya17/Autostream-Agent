"""Intent classification helper module."""

from pydantic import BaseModel, Field

class IntentClassification(BaseModel):
    """Schema for intent classification output."""
    intent: str = Field(
        description="The classified intent of the user's latest message. Must be one of: 'greeting', 'inquiry', 'high_intent'. "
                    "'greeting' is for simple hellos. 'inquiry' is for questions about the product, pricing, or policies. "
                    "'high_intent' is for when the user explicitly wants to buy, upgrade, or sign up."
    )
