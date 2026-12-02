"""Verification tests for University Living PM Assignment MVP."""

from backend.app import (
    CsvUploadPayload,
    SAMPLE_CSV_PATH,
    export_scored_csv,
    get_architecture_roadmap,
    get_journey_blueprint,
    get_leads,
    get_waba_playbooks,
    health,
    post_simulate_uplift,
    score_single_lead,
    serve_index,
    upload_leads_csv,
)
from backend.scoring_engine import LeadInput, score_lead
from backend.waba_simulator import UpliftInput


def test_health_and_static_index():
    h = health()
    assert h["status"] == "ok"

    home = serve_index()
    assert home.path.endswith("index.html")


def test_journey_waba_and_roadmap_endpoints():
    bp = get_journey_blueprint()
    assert len(bp["stages"]) == 6
    assert len(bp["website_hooks"]) == 5

    rm = get_architecture_roadmap()
    assert len(rm["comparison"]) == 5

    waba = get_waba_playbooks()
    assert len(waba["playbooks"]) == 4

    uplift = post_simulate_uplift(UpliftInput(monthly_leads=5000))
    assert uplift["with_waba_ai"]["bookings"] > uplift["baseline"]["bookings"]


def test_all_four_intent_buckets_present():
    data = get_leads()
    buckets = data["summary"]["bucket_counts"]
    assert buckets["High"] >= 2
    assert buckets["Medium"] >= 2
    assert buckets["Potential"] >= 2
    assert buckets["Low"] >= 2


def test_live_scoring_transition_and_csv_upload():
    early_lead = LeadInput(
        lead_id="TEST-1",
        student_name="Test Student",
        journey_stage="University Selection / Offer",
        offer_status="Conditional Offer",
        inquiry_hook="city_listing_page",
        property_page_views=1,
        time_spent_minutes=4.0,
        call_count=1,
        call_duration_mins=3.0,
        call_transcript="Waiting on UCL conditional offer confirmation.",
        waba_messages_sent=2,
        waba_replies_received=1,
        waba_avg_reply_mins=60.0,
        waba_chat_log="Will update once offer turns unconditional.",
    )
    res1 = score_lead(early_lead)
    assert res1["intent_bucket"] in {"Potential", "Medium"}

    # Simulate student paying deposit + checkout drop + positive call
    high_lead = early_lead.model_copy(
        update={
            "journey_stage": "Tuition Deposit Paid",
            "offer_status": "Unconditional + Deposit Paid",
            "inquiry_hook": "booking_checkout_drop",
            "property_page_views": 5,
            "time_spent_minutes": 18.0,
            "checkout_abandoned": True,
            "call_transcript": "Paid my UCL tuition deposit today, parents ready to pay holding deposit.",
            "waba_avg_reply_mins": 5.0,
            "waba_chat_log": "Send the booking link and installment plan, ready to book now!",
        }
    )
    res2 = score_single_lead(high_lead)
    assert res2["intent_bucket"] == "High"
    assert res2["total_score"] > res1["total_score"]
    assert len(res2["score_attribution"]) >= 5

    csv_text = SAMPLE_CSV_PATH.read_text(encoding="utf-8")
    up = upload_leads_csv(CsvUploadPayload(filename="sample.csv", csv_text=csv_text))
    assert len(up["leads"]) == 16

    exp = export_scored_csv()
    assert exp.status_code == 200
