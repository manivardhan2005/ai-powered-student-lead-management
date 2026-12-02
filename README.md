# University Living - PM Assignment MVP

An interactive Product Management deliverable & working full-stack **4-tab MVP** addressing all three pillars of the University Living PM assignment plus a transparent Production Roadmap:

1. **Tab 1 - Domain & UCL London PG Journey** - End-to-end 6-stage student timeline (`Profile Building` → `University Hunt` → `Selection & Offers` → `Tuition Deposit` → `CAS & Visa` → `Final Travel & Settling In`), accommodation search intensity curve, and website hook hierarchy.
2. **Tab 2 - Meta WABA Multi-Agent Growth Engine (DoubleTick / AiSensy)** - Interactive **simulated** WhatsApp Business API playbook stepper (Property-Page `<60s` Concierge, Offer-to-Deposit Drip, Checkout-Drop Recovery, Post-Booking VAS Cross-Sell) + editable Funnel Uplift Simulator using **illustrative assumptions**.
3. **Tab 3 - Lead Intent & Sales Command Center (Working MVP)** - Multi-channel **rule-based scoring and keyword/lexicon NLP engine** (`Web/App 35` + `Calls 25` + `WABA 25` + `CRM 15` = `0–100`) classifying simulated leads into **`High`**, **`Medium`**, **`Potential`**, and **`Low`** buckets with point-by-point explainability, Student 360° profile, auto-drafted WhatsApp replies, real-time event simulation, and batch CSV upload/export (with LLM integration planned for production).
4. **Tab 4 - MVP vs. Production Roadmap** - Transparent layer-by-layer comparison separating what is simulated/rule-based in this MVP from planned live Meta WABA, web analytics, call ASR/LLM, and CRM integrations.

## Quick Start (Windows PowerShell)

```powershell
# 1. Install dependencies (if not already installed)
pip install -r requirements.txt

# 2. Run the MVP server
.\run.ps1
# or:
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Then open **http://127.0.0.1:8000** in your browser.

## Project Structure

- `backend/scoring_engine.py` - Multi-channel rule-based scoring and keyword/lexicon NLP extraction (`High`, `Medium`, `Potential`, `Low`), point-by-point attribution, VAS matching, and template-based WABA draft generator.
- `backend/waba_simulator.py` - Simulated Meta WABA (DoubleTick / AiSensy) conversation playbooks & illustrative conversion uplift calculator.
- `backend/sample_data.py` - UCL London PG journey blueprint + 16 simulated multi-channel student leads.
- `backend/app.py` - FastAPI backend serving REST APIs, CSV batch scoring/export, roadmap data, and the interactive 4-tab frontend.
- `frontend/` - Self-contained interactive 4-tab executive web application.
- `data/university_living_leads_sample.csv` - Sample CSV dataset you can edit or re-upload via the UI.
- `docs/PM_Assignment_Strategy_Document.md` - Comprehensive Product Strategy & PRD document with verified sources and explicit assumptions.
- `docs/Pitch_and_Call_Walkthrough_Script.md` - Natural 5-step walkthrough script for the review call.

## Running Tests

```powershell
python -m pytest -p no:langsmith -v
```

## Deploy Live (Render Free Tier / Railway)

This repository includes `render.yaml` and `Procfile` for one-click cloud hosting:
1. Push this repo to GitHub (`git push -u origin main`).
2. In **Render** (`render.com` -> New -> Web Service), connect `manivardhan2005/ai-powered-student-lead-management`.
3. Render automatically reads `render.yaml`:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn backend.app:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/api/health`
4. Share the generated `https://<your-app>.onrender.com` URL in your submission email.

