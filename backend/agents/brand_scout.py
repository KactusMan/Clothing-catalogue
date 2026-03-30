import os
from typing import List, TypedDict, Optional
from langgraph.graph import StateGraph, END
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

# 1. Initialize Supabase Client
url: str = os.environ.get("SUPABASE_URL", "")
key: str = os.environ.get("SUPABASE_KEY", "")
supabase: Client = create_client(url, key)

class BrandScoutState(TypedDict):
    vibe: str
    fabric: str
    results: Optional[List[dict]]

# 2. Flexible DB Node
def filter_brands_node(state: BrandScoutState):
    vibe = state['vibe'].lower()
    fabric = state['fabric'].lower()
    
    # Query Supabase using 'ilike' for case-insensitivity and flexibility
    # Matches fabric name anywhere in the column
    try:
        response = supabase.table("products") \
            .select("*") \
            .ilike("vibe", f"%{vibe}%") \
            .ilike("fabric", f"%{fabric}%") \
            .eq("available", True) \
            .execute()
        
        print(f"DEBUG: Found {len(response.data)} products for vibe='{vibe}' and fabric='{fabric}'")
        return {"results": response.data}
    except Exception as e:
        print(f"Supabase Error: {e}")
        return {"results": []}

workflow = StateGraph(BrandScoutState)
workflow.add_node("filter_brands", filter_brands_node)
workflow.set_entry_point("filter_brands")
workflow.add_edge("filter_brands", END)

app = workflow.compile()
