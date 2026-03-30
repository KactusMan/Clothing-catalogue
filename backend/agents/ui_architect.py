from typing import TypedDict, List, Optional
from langgraph.graph import StateGraph, END

class UIArchitectState(TypedDict):
    weather: dict
    products: List[dict]
    styling: List[dict]
    reasoning: str
    fabric: str
    final_json: Optional[dict]

def format_output_node(state: UIArchitectState):
    # Aggregates everything into a rich JSON for the Pinterest-style frontend
    items = state.get('products', [])
    
    # Enhance products with additional metadata for Pinterest-style display
    enhanced_items = []
    for item in items:
        enhanced_item = {
            "brand": item.get('brand', 'Discovery'),
            "name": item.get('name', 'Curated Piece'),
            "fabric": item.get('fabric', state.get('fabric', 'Cotton')),
            "vibe": item.get('vibe', state.get('vibe', 'minimal')),
            "price": item.get('price', 'Check Store'),
            "available": item.get('available', True),
            "link": item.get('link', '#'),
            "image": item.get('image'),
            "price_tier": item.get('price_tier', 'unknown'),
            "brand_type": item.get('brand_type', 'store'),
            "content": item.get('content', '')
        }
        enhanced_items.append(enhanced_item)
    
    # If no products, create a default one
    if not enhanced_items:
        enhanced_items = [{
            "brand": "Style Agent",
            "name": "Personalized Recommendation",
            "fabric": state.get('fabric', 'Cotton'),
            "vibe": state.get('vibe', 'minimal'),
            "price": "Check Store",
            "available": True,
            "link": "#",
            "image": None,
            "price_tier": "mid_range",
            "brand_type": "store",
            "content": "Curated specifically for your style and occasion"
        }]

    # Enhance styling board with outfit ideas
    enhanced_styling = []
    for style in state.get('styling', []):
        enhanced_style = {
            "accessory": style.get('accessory', 'Classic Footwear'),
            "jewelry": style.get('jewelry', 'Minimalist Accessory'),
            "bag": style.get('bag', 'Versatile Bag'),
            "outfit_base": style.get('outfit_base', 'Classic Outfit'),
            "color_palette": style.get('color_palette', ['#8B7355', '#D2B48C', '#F5F5DC']),
            "style_keywords": style.get('style_keywords', []),
            "occasion_tips": style.get('occasion_tips', [])
        }
        enhanced_styling.append(enhanced_style)

    final_json = {
        "status": "success",
        "context": {
            "temperature": state['weather'].get('temperature'),
            "humidity": state['weather'].get('humidity'),
            "location": state['weather'].get('city'),
            "condition": "Clear"  # Could be enhanced with real weather data
        },
        "recommendations": {
            "fabric": state.get('fabric', 'Cotton'),
            "reasoning": state['reasoning'],
            "items": enhanced_items
        },
        "styling_board": enhanced_styling,
        "style_inspiration": {
            "mood": state.get('vibe', 'minimal'),
            "color_story": enhanced_styling[0].get('color_palette', []) if enhanced_styling else []
        }
    }
    return {"final_json": final_json}

workflow = StateGraph(UIArchitectState)
workflow.add_node("format_output", format_output_node)
workflow.set_entry_point("format_output")
workflow.add_edge("format_output", END)

app = workflow.compile()
