import os
from typing import TypedDict, Optional
from dotenv import load_dotenv

load_dotenv()

async def check_missing_info_node(state):
    city = state.get('city')
    gender = state.get('gender')
    vibe = state.get('vibe')
    occasion = state.get('occasion')
    budget = state.get('budget')
    
    # Check what's missing and ask a stylish question
    missing_info = []
    
    if not gender or gender not in ['male', 'female']:
        missing_info.append('gender')
    if not occasion or occasion == 'casual':
        # Only flag occasion if it seems like the user wants something specific
        pass  # casual is a valid default
    if not budget:
        missing_info.append('budget')
    
    # If gender is missing, prioritize asking for it
    if 'gender' in missing_info:
        return {
            "clarifying_question": "To give you the best style advice, could you tell me if you're looking for men's or women's fashion? Also, what's the occasion - casual hangout, office, wedding, or something else?"
        }
    
    # If budget is missing and we have gender, ask about budget in a non-intrusive way
    if 'budget' in missing_info and gender:
        return {
            "clarifying_question": f"Great! For a {gender} {occasion or 'casual'} look in {city or 'your city'}, do you have a budget range in mind? This helps me suggest the perfect brands from affordable to premium."
        }
    
    # If we have all the basics, continue
    return {"clarifying_question": None}
