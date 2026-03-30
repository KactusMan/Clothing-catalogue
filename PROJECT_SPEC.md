# Project: VibeCheck AI (Pakistan Edition)
**Objective:** An agentic personal stylist that provides localized, weather-aware, and time-specific fashion recommendations for Pakistani brands.

## 1. Core Technical Stack
- **Brain:** Google Gemini 1.5/2.0 Flash (Free Tier via Google AI Studio).
- **Orchestration:** LangGraph (Python) for multi-agent state management.
- **Data Storage:** Supabase (PostgreSQL + pgvector) for product indexing.
- **Frontend:** Next.js + Tailwind CSS (Style: "Soft Minimalism" / "Matcha Latte" aesthetic).
- **APIs:** - Open-Meteo API (Weather - Free).
  - Firecrawl/Crawl4AI (For scraping PK brand catalogs).
  - Pinterest API (or Apify Pinterest Scraper for "Style Boards").

## 2. Multi-Agent Persona Roles
1. **The Context Agent (The Resident):** Detects user location, fetches weather, and determines the "Vibe" (e.g., "Karachi Humidity," "Winter Wedding").
2. **The Brand Scout:** Searches specifically on .pk domains. Maps currency to PKR and checks real-time availability.
3. **The Pinterest Stylist:** Fetches visual "Style Boards" to show how to pair the dress with khussas, jewelry, or bags.
4. **The UI Architect:** Formats the final "Lookbook" into a clean, aesthetic JSON for the React frontend.

## 3. Localization Parameters
- **Fabrics:** Lawn, Khaddar, Silk, Organza, Linen.
- **Occasions:** Nikkah, Dawat, Office, Casual Hangout, University.
- **Regions:** Karachi (Sea Breeze/Humidity), Lahore/Pindi (Extreme Heat/Fog), Islamabad (Rain/Mild).

## 4. Aesthetic Guidelines (UI/UX)
- **Palette:** Soft creams, sage greens, and muted pastels.
- **Navigation:** Single-flow "Story" interface. No cluttered sidebars.
- **Visuals:** High-quality image cards with "Reasoning" badges (e.g., "Best for 2 PM Heat").
