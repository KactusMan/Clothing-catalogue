import os
from typing import TypedDict, Optional
from dotenv import load_dotenv

load_dotenv()

# Try to use Groq, fallback to basic parsing if not available
groq_api_key = os.getenv("GROQ_API_KEY")
if groq_api_key and groq_api_key != "gsk_your_key_here_replace_this":
    from langchain_groq import ChatGroq
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=groq_api_key,
        temperature=0.7
    )
    GROQ_AVAILABLE = True
else:
    GROQ_AVAILABLE = False
    print("WARNING: Groq API key not configured in reasoning_agent. Using fallback mode.")

class ReasoningState(TypedDict):
    city: str
    temperature: float
    fabric: str
    vibe: str
    occasion: Optional[str]
    gender: Optional[str]
    age_group: Optional[str]
    explanation: Optional[str]

async def reasoning_node(state: ReasoningState):
    city = state.get('city', 'Karachi')
    temp = state.get('temperature', 25)
    fabric = state.get('fabric', 'Cotton')
    vibe = state.get('vibe', 'minimal')
    occasion = state.get('occasion', 'casual')
    gender = state.get('gender', 'unisex')
    age = state.get('age_group', 'adult')

    # Fallback if Groq not available
    if not GROQ_AVAILABLE:
        return {
            "explanation": (
                f"For a {occasion} in {city}, {fabric} is such a reliable choice! "
                f"At {temp}°C, you'll want something that stays breathable while keeping your {vibe} look sharp."
            )
        }

    # Empathetic Stylist Prompt
    prompt = (
        f"You are a warm, empathetic, and incredibly stylish Pakistani fashion expert. "
        f"The user is a {age} {gender if gender else ''} in {city} where it's currently {temp}°C. "
        f"They are planning for a {occasion} and want a {vibe} aesthetic. "
        f"\n\nYour task: Write 2-3 engaging, conversational sentences that put you 'in their shoes'. "
        f"Acknowledge the weather (e.g., if it's hot/humid/chilly) and the occasion. "
        f"Explain why {fabric} is the perfect choice for them specifically. "
        f"\n\nTONE: Friendly, peer-to-peer, like a best friend who knows fashion. "
        f"DO NOT use generic AI phrases. No 'As an AI' or 'I recommend'. "
        f"Example: 'Karachi humidity is no joke, but this Linen set is going to be your best friend at the dawat. It's chic, airy, and totally matches that old-money vibe you're going for!'"
    )

    try:
        from langchain_core.messages import HumanMessage
        response = await llm.ainvoke(prompt)
        return {"explanation": response.content.strip()}
    except Exception as e:
        print(f"Reasoning Error: {e}")
        return {
            "explanation": f"Honestly, {fabric} is the perfect move for {city} right now—it's breathable, stylish, and perfect for the {occasion}!"
        }
