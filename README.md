# VoyageAI — Intelligent Multi-Agent Travel Planner

A full-stack multi-agent travel planning application built with **LangGraph**, **FastAPI**, **SQLite**, **React (TypeScript)**, **Tailwind CSS**, and **Leaflet**.

Instead of relying on a single chatbot, five specialized AI agents collaborate through a stateful **LangGraph** workflow, share structured findings, validate budget feasibility, and negotiate revisions before producing a personalized, downloadable travel plan.

## Multi-Agent Architecture

1. **Coordinator Agent (`backend/agents/coordinator_agent.py`)**: Central orchestrator that dispatches tasks, reconciles agent outputs, validates budget/itinerary/accommodation feasibility, triggers bounded revision loops (`MAX_REVISION_ATTEMPTS`), and synthesizes recommendations.
2. **Destination Agent (`backend/agents/destination_agent.py`)**: Resolves coordinates (Google Maps / OpenStreetMap Nominatim), fetches real weather (OpenWeatherMap / Open-Meteo), discovers attractions (Google Places / OpenStreetMap Overpass), and evaluates seasonal suitability.
3. **Budget Agent (`backend/agents/budget_agent.py`)**: Calculates intercity transport, accommodation, food, activities, local transport, miscellaneous expenses, and a **10% emergency reserve**, flagging over-budget plans for revision.
4. **Hotel Agent (`backend/agents/hotel_agent.py`)**: Searches nearby accommodations (Amadeus / OpenStreetMap Overpass), compares prices and proximity to attractions, and adapts to cost-saving revisions.
5. **Itinerary Agent (`backend/agents/itinerary_agent.py`)**: Clusters attractions geographically (nearest-neighbor ordering) and builds a day-wise Morning / Afternoon / Evening schedule with meals, transit durations, and daily expenses.

## Setup Instructions

### 1. Backend Setup
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```
Edit `backend/.env` to add your `GEMINI_API_KEY` or `OPENAI_API_KEY` (plus optional `GOOGLE_MAPS_API_KEY`, `AMADEUS_CLIENT_ID`/`SECRET`, `OPENWEATHER_API_KEY`).  
> **Note:** Even without paid external API keys, the backend uses real open-data APIs (**Open-Meteo** for weather and **OpenStreetMap Nominatim/Overpass** for geocoding, attractions, and accommodations) and clearly labels estimated fields.

Start the FastAPI server:
```powershell
cd backend
.\venv\Scripts\uvicorn main:app --reload --port 8000
```

### 2. Frontend Setup
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

## Testing

Run backend unit tests:
```powershell
cd backend
.\venv\Scripts\pytest tests/
```

Build frontend for production & type-check:
```powershell
cd frontend
npm run build
```

## API Endpoints
- `GET /api/health` — Backend & configured provider status
- `POST /api/trips/plan` — Start a multi-agent travel planning workflow
- `GET /api/trips/{trip_id}/stream` — Server-Sent Events (SSE) stream of live agent execution states
- `GET /api/trips/{trip_id}` — Fetch live state or completed `FinalTravelPlan`
- `GET /api/trips` — List saved trips from SQLite
- `PATCH /api/trips/{trip_id}` — Modify dates, budget, hotel, activities, or regenerate itinerary
