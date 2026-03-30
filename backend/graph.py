from typing import TypedDict, List, Optional, Annotated
from langgraph.graph import StateGraph, END, MessagesState
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

# Import nodes
from .agents.context_agent import fetch_weather_node, fabric_decision_node
from .agents.search_agent import fashion_search_node
from .agents.pinterest_agent import styling_node
from .agents.reasoning_agent import reasoning_node
from .agents.ui_architect import format_output_node
from .agents.context_extractor import extract_context_node
from .agents.clarifier import check_missing_info_node

class MasterState(MessagesState):
    city: str
    vibe: str
    gender: Optional[str]
    occasion: Optional[str]
    budget: Optional[str]
    age_group: Optional[str]
    temperature: Optional[float]
    humidity: Optional[int]
    recommended_fabric: Optional[str]
    search_results: Optional[List[dict]]
    styling_ideas: Optional[List[dict]]
    final_explanation: Optional[str]
    final_json: Optional[dict]
    clarifying_question: Optional[str]

async def orchestrate_context(state: MasterState):
    latest_msg = state['messages'][-1].content

    try:
        # Extract context
        extracted = await extract_context_node(
            latest_msg,
            state.get('city', 'Karachi'),
            state.get('vibe', 'minimal'),
            state.get('gender')
        )
    except Exception as e:
        print(f"Context extraction error: {e}")
        extracted = {
            "city": state.get('city', 'Karachi'),
            "occasion": "casual",
            "vibe": state.get('vibe', 'minimal'),
            "gender": state.get('gender'),
            "budget": None,
            "age_group": None
        }

    try:
        # Fetch weather
        weather = await fetch_weather_node({"city": extracted.get('city', 'Karachi')})
    except Exception as e:
        print(f"Weather fetch error: {e}")
        weather = {"temperature": 28, "humidity": 60}

    return {
        "city": extracted.get('city', 'Karachi'),
        "occasion": extracted.get('occasion', 'casual'),
        "vibe": extracted.get('vibe', state.get('vibe', 'minimal')),
        "gender": extracted.get('gender'),
        "budget": extracted.get('budget'),
        "age_group": extracted.get('age_group'),
        "temperature": weather.get('temperature', 28),
        "humidity": weather.get('humidity', 60)
    }

async def orchestrate_clarifier(state: MasterState):
    # Check if we need more info
    try:
        res = await check_missing_info_node(state)
        return res
    except Exception as e:
        print(f"Clarifier error: {e}")
        return {"clarifying_question": None}

def routing_node(state: MasterState):
    # If a clarifying question was asked, stop and return it
    if state.get('clarifying_question'):
        return "ui" # Go straight to UI to format the question
    else:
        return "fabric"

def orchestrate_fabric(state: MasterState):
    try:
        res = fabric_decision_node({
            "temperature": state.get('temperature', 28),
            "humidity": state.get('humidity', 60),
            "city": state.get('city', 'Karachi')
        })
        return res
    except Exception as e:
        print(f"Fabric decision error: {e}")
        return {"recommended_fabric": "Cotton", "reasoning": "Cotton is a versatile choice for most weather conditions."}

def orchestrate_search(state: MasterState):
    query_location = state.get('city', 'Karachi')
    query_occasion = state.get('occasion', 'casual')
    query_gender = state.get('gender')
    query_budget = state.get('budget', '')

    try:
        res = fashion_search_node({
            "vibe": state.get('vibe', 'minimal'),
            "location": query_location,
            "fabric": state.get('recommended_fabric', 'Cotton'),
            "gender": query_gender,
            "budget": query_budget,
            "occasion": query_occasion
        })
        return {"search_results": res.get('search_results', [])}
    except Exception as e:
        print(f"Search error: {e}")
        return {"search_results": []}

async def orchestrate_styling(state: MasterState):
    try:
        res = await styling_node({
            "vibe": state.get('vibe', 'minimal'),
            "fabric": state.get('recommended_fabric', 'Cotton'),
            "occasion": state.get('occasion', 'casual'),
            "gender": state.get('gender')  # Pass actual gender (can be None)
        })
        return {"styling_ideas": res.get('styling_ideas', [])}
    except Exception as e:
        print(f"Styling error: {e}")
        return {"styling_ideas": []}

async def orchestrate_reasoning(state: MasterState):
    try:
        res = await reasoning_node({
            "city": state.get('city', 'Karachi'),
            "temperature": state.get('temperature', 28),
            "fabric": state.get('recommended_fabric', 'Cotton'),
            "vibe": state.get('vibe', 'minimal'),
            "occasion": state.get('occasion', 'casual'),
            "gender": state.get('gender'),
            "age_group": state.get('age_group')
        })
        return {"final_explanation": res.get('explanation', '')}
    except Exception as e:
        print(f"Reasoning error: {e}")
        return {"final_explanation": f"Perfect fabric choice for {state.get('city', 'Karachi')} weather."}

def orchestrate_ui(state: MasterState):
    # If we have a clarifying question, return it directly
    if state.get('clarifying_question'):
        clarifying_json = {
            "status": "clarifying",
            "question": state['clarifying_question'],
            "context": {
                "city": state.get('city'),
                "vibe": state.get('vibe'),
                "gender": state.get('gender')
            }
        }
        return {"final_json": clarifying_json}
    
    # Normal flow - build the lookbook
    final_explanation = state.get('final_explanation', '')

    products = []
    if state.get('search_results'):
        for r in state['search_results']:
            # Clean up brand name
            brand = r['title'].split(' - ')[0] if ' - ' in r['title'] else r['source'].split('.')[0].capitalize()
            products.append({
                "brand": brand,
                "name": r['title'],
                "fabric": state.get('recommended_fabric', 'Cotton'),
                "vibe": state.get('vibe', 'minimal'),
                "price": "Check Store",
                "available": True,
                "link": r.get('link', '#'),
                "image": r.get('image', None)
            })

    # If no products, provide curated dynamic recommendations instead of "Style Agent"
    if not products:
        vibe = state.get('vibe', 'minimal').capitalize()
        gender = state.get('gender', 'unisex')
        default_brands = ["Khaadi", "Sapphire", "Outfitters", "J.", "Limelight"]
        
        for brand in default_brands[:4]:
            products.append({
                "brand": brand,
                "name": f"{vibe} {state.get('recommended_fabric', 'Cotton')} Collection",
                "fabric": state.get('recommended_fabric', 'Cotton'),
                "vibe": state.get('vibe', 'minimal'),
                "price": "PKR",
                "available": True,
                "link": f"https://duckduckgo.com/?q={brand}+Pakistan+online+store",
                "image": None
            })

    res = format_output_node({
        "weather": {
            "temperature": state.get('temperature', 25),
            "humidity": state.get('humidity', 50),
            "city": state.get('city', 'Karachi')
        },
        "products": products,
        "styling": state.get('styling_ideas', []),
        "reasoning": final_explanation,
        "fabric": state.get('recommended_fabric', 'Cotton')
    })
    return {"final_json": res['final_json']}

workflow = StateGraph(MasterState)
workflow.add_node("context", orchestrate_context)
workflow.add_node("clarifier", orchestrate_clarifier)
workflow.add_node("fabric", orchestrate_fabric)
workflow.add_node("search", orchestrate_search)
workflow.add_node("styling", orchestrate_styling)
workflow.add_node("reasoning", orchestrate_reasoning)
workflow.add_node("ui", orchestrate_ui)

workflow.set_entry_point("context")
workflow.add_edge("context", "clarifier")
workflow.add_conditional_edges("clarifier", routing_node, {"fabric": "fabric", "ui": "ui"})
workflow.add_edge("fabric", "search")
workflow.add_edge("search", "styling")
workflow.add_edge("styling", "reasoning")
workflow.add_edge("reasoning", "ui")
workflow.add_edge("ui", END)

app = workflow.compile()
