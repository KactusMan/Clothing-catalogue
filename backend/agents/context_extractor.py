import os
from typing import TypedDict, Optional
from dotenv import load_dotenv
import json

load_dotenv()

# Try to use Groq, fallback to basic parsing if not available
groq_api_key = os.getenv("GROQ_API_KEY")
if groq_api_key and groq_api_key != "gsk_your_key_here_replace_this":
    from langchain_groq import ChatGroq
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=groq_api_key,
        temperature=0.3
    )
    GROQ_AVAILABLE = True
else:
    GROQ_AVAILABLE = False
    print("WARNING: Groq API key not configured. Using basic fallback mode.")

async def extract_context_node(message: str, current_city: str, current_vibe: str, current_gender: Optional[str] = None):
    # Fallback if Groq is not available
    if not GROQ_AVAILABLE:
        # Basic keyword extraction fallback
        message_lower = message.lower()
        extracted_gender = None
        if any(word in message_lower for word in ['guy', 'man', 'boy', 'male', 'men']):
            extracted_gender = 'male'
        elif any(word in message_lower for word in ['girl', 'woman', 'lady', 'female', 'women']):
            extracted_gender = 'female'
        
        extracted_city = current_city
        for city in ['karachi', 'lahore', 'islamabad', 'rawalpindi', 'faisalabad', 'multan', 'peshawar']:
            if city in message_lower:
                extracted_city = city.capitalize()
                break
        
        return {
            "city": extracted_city,
            "occasion": "casual",
            "vibe": current_vibe,
            "gender": extracted_gender or current_gender,
            "budget": None,
            "age_group": "adult",
            "feeling": "neutral"
        }
    
    prompt = (
        f"You are a master context extractor for a Pakistani fashion assistant. "
        f"From the user message: '{message}', extract the following fields in JSON format:\n"
        f"- city (Pakistani city like Karachi, Lahore, Islamabad, etc.; current default: {current_city})\n"
        f"- occasion (e.g., wedding, nikkah, dawat, office, casual, university, party)\n"
        f"- vibe (e.g., minimal, old money, boho, traditional, modern; current default: {current_vibe})\n"
        f"- gender (strictly 'male' or 'female' or null; current default: {current_gender})\n"
        f"- budget (specific PKR amount or null)\n"
        f"- age_group (teen, young_adult, adult, or senior)\n"
        f"- feeling (detect user's mood: stressed, excited, relaxed, confused, etc.)\n"
        f"\nReturn ONLY the JSON object. No markdown, no explanation."
    )

    try:
        from langchain_core.messages import HumanMessage
        response = await llm.ainvoke(prompt)
        text = response.content.replace('```json', '').replace('```', '').strip()
        data = json.loads(text)
        # Fill defaults if missing
        if not data.get('city'): data['city'] = current_city
        if not data.get('vibe'): data['vibe'] = current_vibe
        if not data.get('gender'): data['gender'] = current_gender
        if not data.get('occasion'): data['occasion'] = 'casual'
        if not data.get('age_group'): data['age_group'] = 'adult'
        return data
    except Exception as e:
        print(f"Extraction Error: {e}")
        return {"city": current_city, "occasion": "casual", "vibe": current_vibe, "gender": current_gender, "age_group": "adult"}
