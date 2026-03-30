# VibeCheck AI - Setup Guide

## 🚀 Quick Start

### 1. Install Python Dependencies

```bash
cd C:\Users\User\Desktop\vibecheck-pk
pip install -r backend/requirements.txt
```

Or install manually:
```bash
pip install langgraph langchain-groq fastapi uvicorn python-dotenv pydantic requests httpx supabase ddgs
```

### 2. Get Your Groq API Key (FREE!)

1. Go to https://groq.com
2. Click "Get API Key" or sign in
3. Create a new API key
4. Copy the key (starts with `gsk_`)

**Why Groq?**
- **FREE** tier with generous limits (much better than Google Gemini)
- **Llama 3.3 70B** model - extremely fast and powerful
- No credit card required for free tier

### 3. Configure Your API Key

Open `.env` file and replace the placeholder:

```env
GROQ_API_KEY=gsk_your_actual_key_here
```

### 4. Start the Backend

```bash
python -m backend.main
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 5. Start the Frontend

In a new terminal:
```bash
cd frontend
npm run dev
```

Open http://localhost:3000

---

## 🎯 What Changed

### Migrated from Google Gemini to Groq

**Before (Google Gemini):**
- ❌ `gemini-1.5-flash` returning 404 errors
- ❌ API key getting exhausted quickly
- ❌ Limited free tier

**After (Groq):**
- ✅ `llama-3.3-70b-versatile` - blazing fast
- ✅ Generous free tier
- ✅ Better reasoning for fashion context
- ✅ Automatic fallback mode if API key not configured

### Fixed Issues

1. **Gender Hardcoding** - Fixed! No longer defaults to female recommendations
2. **Search Errors** - Fixed! Works with or without ddgs package
3. **Missing Clarifying Questions** - Fixed! Bot now asks for gender/budget
4. **KeyError Crashes** - Fixed! All nodes have proper error handling
5. **Weather API Failures** - Fixed! Graceful fallback to defaults

---

## 🧪 Test It!

Try these prompts:

1. **"I'm a guy, need outfit for Karachi wedding"**
   - Should recognize male gender
   - Recommend men's sherwani/kurta
   - NOT jhumkas or women's items

2. **"What should I wear for office in Islamabad? I'm male"**
   - Should suggest men's office wear
   - Weather-appropriate fabric

3. **"Traditional casual for Lahore, budget 5000 PKR"**
   - Should ask clarifying question about gender if not specified
   - Show Pakistani brand links

---

## 🛠️ Fallback Mode

If you don't configure Groq API key, the app runs in **fallback mode**:
- ✅ Gender detection from keywords (guy/man → male, girl/woman → female)
- ✅ City detection from message
- ✅ Pre-defined styling templates
- ✅ Works completely offline (no LLM calls)

But you'll see warnings in console:
```
WARNING: Groq API key not configured. Using basic fallback mode.
```

---

## 📦 Package Notes

### ddgs (DuckDuckGo Search)
- Optional but recommended for real web search
- If not installed, uses fallback Pakistani brand links
- Install: `pip install ddgs`

### langchain-groq
- Required for AI features
- Uses Llama 3.3 70B model
- Fast inference on Groq's hardware

---

## 🎨 Features

### Multi-Agent System
1. **Context Agent** - Extracts city, occasion, vibe, gender from messages
2. **Weather Agent** - Fetches real-time weather via Open-Meteo (free)
3. **Fabric Agent** - Recommends fabric based on weather
4. **Search Agent** - Finds Pakistani fashion brands
5. **Styling Agent** - Creates styling boards (accessories, jewelry, bags)
6. **Reasoning Agent** - Explains why fabric is perfect
7. **UI Architect** - Formats everything into beautiful JSON

### Gender-Aware Styling
- **Male**: Kurta, Peshawari Chappal, Watches, etc.
- **Female**: Kurta sets, Khussas, Earrings, etc.
- **Unisex**: Neutral options when gender unknown

### Pakistani Brand Integration
- Khaadi
- Gul Ahmed
- Sapphire
- Outfitters
- Limelight
- Beechtree

---

## 🔧 Troubleshooting

### Backend won't start
```bash
# Check Python version (need 3.10+)
python --version

# Reinstall dependencies
pip install -r backend/requirements.txt --force-reinstall
```

### Frontend shows "Failed to fetch"
1. Make sure backend is running on port 8000
2. Check CORS settings in `backend/main.py`
3. Try http://localhost:8000 in browser

### Groq API Error
1. Check API key in `.env` starts with `gsk_`
2. Make sure no extra spaces in key
3. Visit https://console.groq.com to verify key is active

### Search not working
- Install ddgs: `pip install ddgs`
- Or it will use fallback brand links

---

## 📝 API Endpoints

### POST /api/chat
```json
{
  "message": "I need outfit for wedding",
  "city": "Karachi",
  "vibe": "traditional",
  "gender": "male",
  "history": []
}
```

Response:
```json
{
  "chat_response": "For a traditional wedding in Karachi...",
  "lookbook": {
    "status": "success",
    "context": {...},
    "recommendations": {...},
    "styling_board": [...]
  },
  "extracted_context": {
    "city": "Karachi",
    "vibe": "traditional",
    "gender": "male"
  }
}
```

---

##  Model Comparison

| Feature | Google Gemini | Groq Llama 3.3 70B |
|---------|--------------|-------------------|
| Speed | Good | ⚡ Blazing Fast |
| Free Tier | Limited | ✅ Generous |
| Context Window | 1M tokens | 128K tokens |
| Accuracy | Good | ✅ Excellent |
| Setup | API Key | API Key |

**Winner: Groq** 🏆

---

## 🎯 Next Steps

1. Get Groq API key from https://groq.com
2. Add it to `.env`
3. Restart backend
4. Enjoy AI-powered styling!

For questions or issues, check the logs:
```bash
# Backend logs will show:
- Context extraction
- Weather fetch
- Search results
- Any errors
```

Happy styling! ✨
