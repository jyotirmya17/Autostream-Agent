"""Lead capture tool module."""

from datetime import datetime

def mock_lead_capture(name: str, email: str, platform: str) -> dict:
    """
    Mocks capturing a lead.
    
    CRITICAL RULE: This function must NEVER be called unless all three fields
    (name, email, platform) are non-empty and valid.
    
    Args:
        name (str): The user's name.
        email (str): The user's email.
        platform (str): The platform they create content for.
        
    Returns:
        dict: Status and details of the captured lead.
    """
    if not name or not email or not platform:
        raise ValueError("Missing required fields for lead capture.")
        
    print(f"[LEAD CAPTURED] Name: {name} | Email: {email} | Platform: {platform}")
    
    return {
        "status": "success",
        "message": f"Lead captured successfully: {name}, {email}, {platform}",
        "timestamp": datetime.now().isoformat()
    }
