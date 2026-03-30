import os
from typing import List, TypedDict, Optional
from langgraph.graph import StateGraph, END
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
        temperature=0.8
    )
    GROQ_AVAILABLE = True
else:
    GROQ_AVAILABLE = False
    print("WARNING: Groq API key not configured in pinterest_agent. Using fallback mode.")

class PinterestState(TypedDict):
    vibe: str
    fabric: str
    occasion: Optional[str]
    gender: Optional[str]
    styling_ideas: Optional[List[dict]]

async def styling_node(state: PinterestState):
    vibe = state.get('vibe', 'minimal')
    fabric = state.get('fabric', 'Cotton')
    occasion = state.get('occasion', 'casual')
    gender = state.get('gender')

    styling_gender = gender if gender in ['male', 'female'] else 'unisex'

    # IMPROVED FALLBACKS - VARIED OUTFITS BY OCCASION
    if not GROQ_AVAILABLE:
        if styling_gender == 'male':
            fallbacks = {
                "minimal": {
                    "accessory": "White Sneakers",
                    "jewelry": "Minimalist Watch",
                    "bag": "Slim Wallet",
                    "outfit_base": "Oxford Shirt & Chinos",
                    "color_palette": ["#F8F9FA", "#6C757D", "#212529"],
                    "style_keywords": ["clean", "modern", "sophisticated"],
                    "occasion_tips": ["Keep it crisp", "Minimal accessories"]
                },
                "traditional": {
                    "accessory": "Black Peshawari Chappal",
                    "jewelry": "Silver Signet Ring",
                    "bag": "Leather Wallet",
                    "outfit_base": "White Kurta Pajama",
                    "color_palette": ["#FFFFFF", "#000000", "#F4F1DE"],
                    "style_keywords": ["heritage", "timeless"],
                    "occasion_tips": ["Proper fit", "Add waistcoat for formality"]
                },
                "old money": {
                    "accessory": "Suede Oxford Shoes",
                    "jewelry": "Gold Cufflinks",
                    "bag": "Leather Briefcase",
                    "outfit_base": "Beige Blazer & White Shirt",
                    "color_palette": ["#C2B280", "#F5F5DC", "#000080"],
                    "style_keywords": ["refined", "elegant"],
                    "occasion_tips": ["Tailoring is key", "Less is more"]
                },
                "boho": {
                    "accessory": "Woven Sandals",
                    "jewelry": "Beaded Bracelet",
                    "bag": "Canvas Messenger",
                    "outfit_base": "Linen Shirt & Jeans",
                    "color_palette": ["#E2725B", "#F4D03F", "#8B4513"],
                    "style_keywords": ["free-spirited", "artistic"],
                    "occasion_tips": ["Layer with vest", "Earthy tones"]
                }
            }
        elif styling_gender == 'female':
            fallbacks = {
                "minimal": {
                    "accessory": "Tan Leather Flats",
                    "jewelry": "Small Gold Hoops",
                    "bag": "Structured Tote",
                    "outfit_base": "Linen Shirt & Trousers",
                    "color_palette": ["#F5F0E8", "#C9B99A", "#4A4A4A"],
                    "style_keywords": ["effortless", "chic"],
                    "occasion_tips": ["Statement watch", "Natural makeup"]
                },
                "traditional": {
                    "accessory": "Embroidered Khussa",
                    "jewelry": "Pearl Earrings",
                    "bag": "Potli Bag",
                    "outfit_base": "Embroidered Kurta Set",
                    "color_palette": ["#8B0000", "#D4AF37", "#1A0A0A"],
                    "style_keywords": ["elegant", "festive"],
                    "occasion_tips": ["Drape dupatta well", "Add bangles"]
                },
                "old money": {
                    "accessory": "Block Heels",
                    "jewelry": "Pearl Studs",
                    "bag": "Top-handle Bag",
                    "outfit_base": "Ivory Organza Suit",
                    "color_palette": ["#EDE0CC", "#C4A882", "#2C2416"],
                    "style_keywords": ["sophisticated", "luxurious"],
                    "occasion_tips": ["Quality fabric", "Minimal jewelry"]
                },
                "boho": {
                    "accessory": "Silver Kolhapuri Chappals",
                    "jewelry": "Stacked Silver Bangles",
                    "bag": "Embroidered Pouch",
                    "outfit_base": "Printed Cotton Kurta",
                    "color_palette": ["#D4956A", "#8B4513", "#F4D03F"],
                    "style_keywords": ["artistic", "vibrant"],
                    "occasion_tips": ["Mix prints", "Layered necklaces"]
                }
            }
        else:  # unisex
            fallbacks = {
                "minimal": {
                    "accessory": "White Sneakers",
                    "jewelry": "Minimalist Watch",
                    "bag": "Slim Backpack",
                    "outfit_base": "Linen Shirt & Jeans",
                    "color_palette": ["#F5F5F5", "#8B8B8B", "#2C2C2C"],
                    "style_keywords": ["clean", "versatile"],
                    "occasion_tips": ["Roll sleeves", "Keep wrinkle-free"]
                },
                "traditional": {
                    "accessory": "Leather Sandals",
                    "jewelry": "Simple Bracelet",
                    "bag": "Leather Satchel",
                    "outfit_base": "Cotton Kurta Set",
                    "color_palette": ["#F4E4C1", "#6B4423", "#1A1A1A"],
                    "style_keywords": ["timeless", "comfortable"],
                    "occasion_tips": ["Proper length", "Add shawl for evening"]
                },
                "old money": {
                    "accessory": "Leather Loafers",
                    "jewelry": "Classic Watch",
                    "bag": "Structured Bag",
                    "outfit_base": "Beige Linen Blazer",
                    "color_palette": ["#C9B99A", "#4A4A4A", "#F5F5DC"],
                    "style_keywords": ["refined", "elegant"],
                    "occasion_tips": ["Tailoring matters", "Quality fabrics"]
                },
                "boho": {
                    "accessory": "Suede Boots",
                    "jewelry": "Leather Cord Necklace",
                    "bag": "Fringe Bag",
                    "outfit_base": "Earth-Tone Linen Set",
                    "color_palette": ["#8B7355", "#D2B48C", "#654321"],
                    "style_keywords": ["earthy", "relaxed"],
                    "occasion_tips": ["Layer textures", "Natural fabrics"]
                }
            }
        return {"styling_ideas": [fallbacks.get(vibe.lower() if vibe else 'minimal', fallbacks["minimal"])]}

    # DYNAMIC AI PROMPT - Varied outfits based on occasion
    prompt = (
        f"You are a Pakistani fashion stylist. For a {vibe} {occasion} look using {fabric} fabric, "
        f"suggest ONE styling board entry tailored for {styling_gender} gender. "
        f"\n\nCRITICAL - Match outfit to occasion:"
        f"\n• office/formal = dress shirts, trousers, blazers, loafers (NOT kurta unless traditional office)"
        f"\n• casual/hangout/university = jeans, tshirts, polo shirts, sneakers, casual shirts"
        f"\n• wedding/nikkah/formal = sherwani, dress suits, formal kurta, dress shoes"
        f"\n• party/dawat = stylish pret, dress pants, fashionable tops"
        f"\n\nReturn ONLY valid JSON with these exact keys:\n"
        f"- accessory: (footwear matching occasion: sneakers casual, loafers office, dress shoes formal)\n"
        f"- jewelry: (ONE accessory - watch for men, earrings/bracelet for women)\n"
        f"- bag: (gender-appropriate: wallet/briefcase/backpack for men, clutch/handbag for women - NO tote bags for men!)\n"
        f"- outfit_base: (2-4 words - VARIED: 'Oxford Shirt & Chinos' office, 'Polo & Jeans' casual, 'Sherwani' wedding)\n"
        f"- color_palette: (exactly 3 hex color codes matching the vibe)\n"
        f"- style_keywords: (3-5 style descriptors)\n"
        f"- occasion_tips: (2 short practical tips)\n"
        f"\nNO markdown, ONLY JSON."
    )

    try:
        response = await llm.ainvoke(prompt)
        text = response.content.replace('```json', '').replace('```', '').strip()
        idea = json.loads(text)
        return {"styling_ideas": [idea]}
    except Exception as e:
        print(f"Styling AI Error: {e}")
        # Fallback on error
        if styling_gender == 'male':
            return {"styling_ideas": [{
                "accessory": "White Sneakers",
                "jewelry": "Minimalist Watch",
                "bag": "Slim Wallet",
                "outfit_base": "Oxford Shirt & Chinos",
                "color_palette": ["#F8F9FA", "#6C757D", "#212529"],
                "style_keywords": ["clean", "modern"],
                "occasion_tips": ["Keep it crisp", "Minimal accessories"]
            }]}
        else:
            return {"styling_ideas": [{
                "accessory": "Tan Flats",
                "jewelry": "Gold Hoops",
                "bag": "Structured Bag",
                "outfit_base": "Linen Shirt & Trousers",
                "color_palette": ["#F5F0E8", "#C9B99A", "#4A4A4A"],
                "style_keywords": ["effortless", "chic"],
                "occasion_tips": ["Statement watch", "Natural makeup"]
            }]}

workflow = StateGraph(PinterestState)
workflow.add_node("styling", styling_node)
workflow.set_entry_point("styling")
workflow.add_edge("styling", END)

app = workflow.compile()
