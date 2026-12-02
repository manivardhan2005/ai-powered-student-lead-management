"""FastAPI Application serving the University Living PM Assignment MVP."""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.sample_data import (
    RAW_SAMPLE_LEADS,
    UCL_JOURNEY_BLUEPRINT,
    get_scored_sample_leads,
    write_sample_csv,
)
from backend.scoring_engine import LeadInput, score_lead
from backend.waba_simulator import WABA_PLAYBOOKS, UpliftInput, simulate_waba_uplift


BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATA_DIR = BASE_DIR / "data"
SAMPLE_CSV_PATH = DATA_DIR / "university_living_leads_sample.csv"

# Ensure sample CSV exists on startup without failing on read-only filesystems
try:
    if not SAMPLE_CSV_PATH.exists():
        write_sample_csv(SAMPLE_CSV_PATH)
except OSError:
    pass

app = FastAPI(
    title="University Living - PM Assignment MVP",
    description="Study Abroad Journey, Meta WABA Growth Engine, and AI Multi-Channel Lead Intent Platform",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.middleware("http")
async def disable_static_cache(request, call_next):
    response = await call_next(request)
    if request.url.path == "/" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


def _build_summary(scored_leads: List[Dict[str, Any]]) -> Dict[str, Any]:
    buckets = {"High": 0, "Medium": 0, "Potential": 0, "Low": 0}
    sentiments = {"Positive": 0, "Constructive": 0, "Neutral": 0, "Negative": 0}
    total_score = 0.0
    high_value_pipeline_usd = 0

    for item in scored_leads:
        b = item["intent_bucket"]
        buckets[b] = buckets.get(b, 0) + 1
        s = item["aggregated_sentiment"]
        sentiments[s] = sentiments.get(s, 0) + 1
        total_score += item["total_score"]
        if b in {"High", "Medium"}:
            # Est. annual PBSA GMV (~50 wks * weekly rent * 1.25 GBP->USD)
            high_value_pipeline_usd += int(item["budget_gbp_week"] * 50 * 1.25)

    count = max(1, len(scored_leads))
    return {
        "total_leads": len(scored_leads),
        "avg_intent_score": round(total_score / count, 1),
        "bucket_counts": buckets,
        "sentiment_counts": sentiments,
        "priority_pipeline_gmv_usd": high_value_pipeline_usd,
        "est_commission_at_8pct_usd": round(high_value_pipeline_usd * 0.08),
    }


@app.get("/")
def serve_index() -> FileResponse:
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/api/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "service": "university-living-pm-mvp"}


@app.get("/api/journey-blueprint")
def get_journey_blueprint() -> Dict[str, Any]:
    return UCL_JOURNEY_BLUEPRINT


@app.get("/api/roadmap")
def get_architecture_roadmap() -> Dict[str, Any]:
    return {
        "mvp_disclaimer": "Current build is a transparent MVP simulation using realistic synthetic multi-channel records and a deterministic/lexicon NLP scoring engine.",
        "comparison": [
            {
                "layer": "AI Scoring & NLP Engine",
                "mvp_current": "Explainable 4-channel weighted scoring (0–100) + domain-tuned regex/lexicon sentiment & objection extraction",
                "production_target": "LLM semantic extraction (Gemini/GPT) + Gradient Boosted calibration (XGBoost) trained on historical closed-won bookings",
                "phase": "Phase 2 (Weeks 3–6)",
            },
            {
                "layer": "WhatsApp Business API (WABA)",
                "mvp_current": "Interactive simulated DoubleTick/AiSensy playbooks + live draft reply generator",
                "production_target": "Live Meta WABA Cloud API webhooks via DoubleTick (shared team inbox) & AiSensy (drip templates & CTWA attribution)",
                "phase": "Phase 1 (Weeks 1–3)",
            },
            {
                "layer": "Website & App Behavioral Tracking",
                "mvp_current": "Structured sample hook, property view, dwell time, and checkout-drop inputs",
                "production_target": "Real-time event streaming from Segment / GA4 / Mixpanel into Redis feature store",
                "phase": "Phase 1 (Weeks 2–4)",
            },
            {
                "layer": "Call Recording & Speech Analysis",
                "mvp_current": "Text transcript NLP simulation on counselor call notes",
                "production_target": "Telephony integration (Exotel / Ameyo / Ozonetel) -> Whisper ASR diarization -> LLM call summary & sentiment",
                "phase": "Phase 2 (Weeks 4–8)",
            },
            {
                "layer": "CRM & Persistent Storage",
                "mvp_current": "In-memory Python dataset + CSV batch upload & export",
                "production_target": "PostgreSQL + Kafka event bus + bi-directional sync with LeadSquared / Zoho / HubSpot CRM",
                "phase": "Phase 1 (Weeks 1–4)",
            },
        ],
    }


@app.get("/api/waba/playbooks")
def get_waba_playbooks() -> Dict[str, Any]:
    return {
        "playbooks": WABA_PLAYBOOKS,
        "default_uplift": simulate_waba_uplift(UpliftInput()),
    }


@app.post("/api/waba/simulate-uplift")
def post_simulate_uplift(payload: UpliftInput) -> Dict[str, Any]:
    return simulate_waba_uplift(payload)


@app.get("/api/leads")
def get_leads() -> Dict[str, Any]:
    scored = sorted(get_scored_sample_leads(), key=lambda x: x["total_score"], reverse=True)
    return {
        "summary": _build_summary(scored),
        "leads": scored,
    }


@app.post("/api/leads/score")
def score_single_lead(lead: LeadInput) -> Dict[str, Any]:
    return score_lead(lead)


class CsvUploadPayload(BaseModel):
    filename: str = "leads.csv"
    csv_text: str


@app.post("/api/leads/upload-csv")
def upload_leads_csv(payload: CsvUploadPayload) -> Dict[str, Any]:
    text = payload.csv_text.lstrip("\ufeff")
    if not text.strip():
        raise HTTPException(status_code=400, detail="CSV content is empty.")

    reader = csv.DictReader(io.StringIO(text))
    scored: List[Dict[str, Any]] = []
    for idx, row in enumerate(reader, start=1):
        def _bool(val: Any) -> bool:
            return str(val).strip().lower() in {"1", "true", "yes", "y"}

        def _int(val: Any, default: int = 0) -> int:
            try:
                return int(float(str(val).strip()))
            except (ValueError, TypeError):
                return default

        def _float(val: Any, default: float = 0.0) -> float:
            try:
                return float(str(val).strip())
            except (ValueError, TypeError):
                return default

        lead = LeadInput(
            lead_id=row.get("lead_id") or f"CSV-{idx}",
            student_name=row.get("student_name") or f"Student {idx}",
            phone=row.get("phone") or "+91-98XXXXXXXX",
            city_origin=row.get("city_origin") or "India",
            target_city=row.get("target_city") or "London",
            target_university=row.get("target_university") or "UCL London",
            course_level=row.get("course_level") or "PG",
            intake=row.get("intake") or "Sep 2027",
            journey_stage=row.get("journey_stage") or "University Selection / Offer",
            offer_status=row.get("offer_status") or "Conditional Offer",
            budget_gbp_week=_int(row.get("budget_gbp_week"), 280),
            top_property=row.get("top_property") or "iQ Bloomsbury London",
            inquiry_hook=row.get("inquiry_hook") or "city_listing_page",
            property_page_views=_int(row.get("property_page_views"), 1),
            unique_properties_viewed=_int(row.get("unique_properties_viewed"), 1),
            time_spent_minutes=_float(row.get("time_spent_minutes"), 5.0),
            shortlisted_count=_int(row.get("shortlisted_count"), 0),
            virtual_tour_clicks=_int(row.get("virtual_tour_clicks"), 0),
            checkout_abandoned=_bool(row.get("checkout_abandoned")),
            call_count=_int(row.get("call_count"), 0),
            call_duration_mins=_float(row.get("call_duration_mins"), 0.0),
            call_transcript=row.get("call_transcript") or "",
            waba_messages_sent=_int(row.get("waba_messages_sent"), 0),
            waba_replies_received=_int(row.get("waba_replies_received"), 0),
            waba_avg_reply_mins=_float(row.get("waba_avg_reply_mins"), 60.0),
            waba_carousel_clicks=_int(row.get("waba_carousel_clicks"), 0),
            waba_chat_log=row.get("waba_chat_log") or "",
            crm_notes=row.get("crm_notes") or "",
            assigned_agent=row.get("assigned_agent") or "AI Auto-Router",
        )
        scored.append(score_lead(lead))

    if not scored:
        raise HTTPException(status_code=400, detail="CSV contained no lead rows.")

    scored.sort(key=lambda x: x["total_score"], reverse=True)
    return {
        "summary": _build_summary(scored),
        "leads": scored,
    }


@app.get("/api/leads/export-csv")
def export_scored_csv() -> StreamingResponse:
    scored = sorted(get_scored_sample_leads(), key=lambda x: x["total_score"], reverse=True)
    output = io.StringIO()
    cols = [
        "lead_id",
        "student_name",
        "target_university",
        "intake",
        "journey_stage",
        "offer_status",
        "inquiry_hook",
        "total_score",
        "intent_bucket",
        "aggregated_sentiment",
        "call_sentiment",
        "waba_sentiment",
        "sla",
        "next_best_action",
        "assigned_agent",
    ]
    writer = csv.DictWriter(output, fieldnames=cols)
    writer.writeheader()
    for row in scored:
        writer.writerow({k: row.get(k, "") for k in cols})
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=university_living_scored_leads.csv"},
    )
