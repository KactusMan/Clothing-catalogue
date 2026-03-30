from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from .graph import app as agent_graph
from langchain_core.messages import HumanMessage, AIMessage
from typing import List, Optional

app = FastAPI(title="VibeCheck AI Global Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    city: str = "London"
    vibe: str = "minimal"
    gender: Optional[str] = None
    history: List[ChatMessage] = []

@app.get("/")
async def root():
    return {"message": "VibeCheck Global AI API is running!"}

@app.post("/api/chat")
async def chat_vibe(request: ChatRequest):
    try:
        # Reconstruct history
        messages = []
        for msg in request.history:
            if msg.role == 'user':
                messages.append(HumanMessage(content=msg.content))
            else:
                messages.append(AIMessage(content=msg.content))

        # Add latest message
        messages.append(HumanMessage(content=request.message))

        # Initialize state
        inputs = {
            "messages": messages,
            "city": request.city,
            "vibe": request.vibe,
            "gender": request.gender
        }

        # Run the agent graph
        result = await agent_graph.ainvoke(inputs)

        # Check if it's a clarifying question (lookbook will have fewer items or generic ones)
        is_clarifying = result.get('clarifying_question') is not None

        return {
            "chat_response": result.get("final_explanation") or result.get("clarifying_question"),
            "lookbook": result.get("final_json"),
            "extracted_context": {
                "city": result.get("city"),
                "vibe": result.get("vibe"),
                "gender": result.get("gender"),
                "occasion": result.get("occasion")
            }
        }
    except Exception as e:
        import traceback
        print(f"ERROR in /api/chat: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        # Return a graceful error response
        return {
            "chat_response": f"Sorry, I encountered an error: {str(e)}. Please try again.",
            "lookbook": None,
            "extracted_context": {}
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
