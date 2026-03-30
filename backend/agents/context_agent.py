import httpx
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END

# 1. Define the "State"
class AgentState(TypedDict):
    city: str
    temperature: Optional[float]
    humidity: Optional[int]
    recommended_fabric: Optional[str]
    reasoning: Optional[str]

# 2. Real Weather Tool (Open-Meteo)
async def fetch_weather_node(state: AgentState):
    city = state.get('city', 'Karachi').lower()

    try:
        async with httpx.AsyncClient() as client:
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=en&format=json"
            geo_res = await client.get(geo_url)
            geo_data = geo_res.json()

            if not geo_data.get('results'):
                print(f"Weather: City '{city}' not found, using defaults")
                return {"temperature": 28, "humidity": 60}

            location = geo_data['results'][0]
            lat, lon = location['latitude'], location['longitude']

            weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,relative_humidity_2m"
            weather_res = await client.get(weather_url)
            w_data = weather_res.json()

            return {
                "temperature": w_data['current']['temperature_2m'],
                "humidity": w_data['current']['relative_humidity_2m']
            }
    except Exception as e:
        print(f"Weather fetch error for {city}: {e}")
        return {"temperature": 28, "humidity": 60}  # Default to warm weather

# 3. The Stylist Logic Node - Dynamic Fabric Decision Based on Weather
def fabric_decision_node(state: AgentState):
    temp = state.get('temperature', 28)
    humidity = state.get('humidity', 60)
    city = state.get('city', 'Karachi').capitalize()
    occasion = state.get('occasion', 'casual')
    
    # Dynamic fabric selection based on multiple factors
    # Hot & Humid (Karachi summer)
    if temp >= 30 and humidity >= 60:
        fabric = "Lawn"
        reason = f"It's {temp}°C in {city} with {humidity}% humidity. Lawn is your best friend - it's breathable, lightweight, and perfect for the sea breeze."
    
    # Hot & Dry (Lahore/Pindi summer)
    elif temp >= 30 and humidity < 60:
        fabric = "Linen"
        reason = f"At {temp}°C in {city}, Linen will keep you cool. Its natural fibers allow maximum airflow, perfect for dry heat."
    
    # Warm & Pleasant (Spring/Fall)
    elif 24 <= temp < 30:
        fabric = "Cotton"
        reason = f"The weather in {city} is perfect at {temp}°C. Cotton gives you that effortless comfort while looking polished."
    
    # Mild/Cool (Winter evenings, Northern areas)
    elif 15 <= temp < 24:
        fabric = "Khaddar"
        reason = f"It's a pleasant {temp}°C in {city}. Khaddar offers the perfect balance - warm enough for the breeze, light enough for day wear."
    
    # Cold (Winter in Northern Pakistan)
    else:
        fabric = "Karandi"
        reason = f"At {temp}°C, {city} needs Karandi. It's substantial, warm, and perfect for looking sharp in cooler weather."
    
    # Adjust for occasion
    if occasion in ['wedding', 'nikkah', 'formal']:
        if fabric in ['Lawn', 'Cotton']:
            fabric = "Silk"
            reason = f"For a formal occasion in {temp}°C weather, Silk elevates your look while remaining comfortable."
        elif fabric == 'Linen':
            fabric = "Organza"
            reason = f"For your formal look in this weather, Organza provides structure and elegance."
    
    return {"recommended_fabric": fabric, "reasoning": reason}

workflow = StateGraph(AgentState)
workflow.add_node("fetch_weather", fetch_weather_node)
workflow.add_node("decide_fabric", fabric_decision_node)
workflow.set_entry_point("fetch_weather")
workflow.add_edge("fetch_weather", "decide_fabric")
workflow.add_edge("decide_fabric", END)

app = workflow.compile()
