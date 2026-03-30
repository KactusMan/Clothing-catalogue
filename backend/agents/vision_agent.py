import os
import base64
from typing import TypedDict, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv

load_dotenv()

class VisionState(TypedDict):
    image_base64: str
    detected_vibe: Optional[str]
    detected_item: Optional[str]

# Using 'gemini-1.5-flash'
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash", 
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

async def analyze_style_node(state: VisionState):
    message = HumanMessage(
        content=[
            {"type": "text", "text": "Analyze this clothing item. What is the 'vibe' (minimal, old money, boho, or traditional) and item type? Return as: VIBE: [vibe], ITEM: [item]"},
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{state['image_base64']}"},
            },
        ]
    )
    
    try:
        response = await llm.ainvoke([message])
        content = response.content
        vibe = "minimal"
        if "VIBE:" in content:
            vibe = content.split("VIBE:")[1].split(",")[0].strip().lower()
        return {"detected_vibe": vibe, "detected_item": content}
    except Exception as e:
        print(f"Vision Error: {e}")
        return {"detected_vibe": "minimal", "detected_item": "Unknown item"}
