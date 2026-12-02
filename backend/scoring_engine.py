"""Multi-channel AI Lead Intent & Sentiment Scoring Engine for University Living.

Aggregates behavioral signals from:
1. Web / App Platform traction (inquiry hook, repeat property views, dwell time, shortlists)
2. Call conversation transcripts (NLP sentiment, urgency triggers, objections)
3. Meta WhatsApp Business API (WABA) chat logs & engagement latency
4. CRM & Study-Abroad journey milestone readiness

Outputs an explainable 0-100 Intent Score, one of four buckets
(High, Medium, Potential, Low), detected blockers/VAS opportunities,
and an AI-drafted counselor next-best-action + WhatsApp reply.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
from pydantic import BaseModel, Field


class LeadInput(BaseModel):
    lead_id: str
    student_name: str
    phone: str = "+91-98XXXXXXXX"
    city_origin: str = "New Delhi, India"
    target_city: str = "London"
    target_university: str = "UCL London"
    course_level: str = "PG"
    intake: str = "Sep 2027"
    journey_stage: str = "Tuition Deposit Paid"
    offer_status: str = "Unconditional + Deposit Paid"
    budget_gbp_week: int = 320
    top_property: str = "iQ Bloomsbury London"

    # 1. Web / App Signals
    inquiry_hook: str = "property_page"
    property_page_views: int = 4
    unique_properties_viewed: int = 3
    time_spent_minutes: float = 14.5
    shortlisted_count: int = 2
    virtual_tour_clicks: int = 1
    checkout_abandoned: bool = False

    # 2. Call Conversation Signals
    call_count: int = 1
    call_duration_mins: float = 6.5
    call_transcript: str = ""

    # 3. WhatsApp (Meta WABA) Signals
    waba_messages_sent: int = 4
    waba_replies_received: int = 3
    waba_avg_reply_mins: float = 12.0
    waba_carousel_clicks: int = 2
    waba_chat_log: str = ""

    # 4. CRM Context
    crm_notes: str = ""
    assigned_agent: str = "Riya Sharma (UK Desk)"


# Domain-tuned NLP lexicons for international student housing
POSITIVE_URGENCY_PATTERNS: List[Tuple[str, float, str]] = [
    (r"\b(deposit paid|paid.*deposit|tuition deposit)\b", 0.30, "University tuition deposit paid"),
    (r"\b(unconditional|firm offer|cas issued|got my cas|visa applied|visa approved)\b", 0.28, "Offer/CAS/Visa milestone cleared"),
    (r"\b(ready to book|book now|lock.*room|reserve|holding deposit|pay.*today|pay.*week)\b", 0.32, "Explicit booking readiness"),
    (r"\b(parent[s]?.*(agreed|ready|approved|ok)|father.*ready|mom.*ok)\b", 0.24, "Parent financial sign-off"),
    (r"\b(installment|payment plan|tenancy|contract|lease|floor plan|room number)\b", 0.20, "Contract & payment evaluation"),
    (r"\b(distance to|walk.*ucl|tube|commute|bills included|en-?suite|studio)\b", 0.14, "Specific unit & commute verification"),
    (r"\b(virtual tour|video call|viewing|sold out|filling fast|deadline)\b", 0.18, "Inventory urgency / viewing request"),
    (r"\b(yes|sure|great|perfect|sounds good|send.*link|share.*link)\b", 0.12, "Affirmative conversational tone"),
]

FRICTION_OBJECTION_PATTERNS: List[Tuple[str, float, str, str]] = [
    (r"\b(no guarantor|uk guarantor|guarantor issue|don't have.*guarantor)\b", -0.05, "Needs UK Guarantor", "Check Guarantor Partner / Eligible PBSA Terms"),
    (r"\b(conditional|waiting.*offer|awaiting.*result|exam pending|ielts|toefl|gre)\b", -0.22, "Awaiting Offer/Exam", "Set Offer-Trigger WABA Drip + Flexible Cancellation Filter"),
    (r"\b(too expensive|over budget|cheaper|costly|high rent|discount|cashback)\b", -0.14, "Price Sensitivity", "Send Value PBSA Carousel + Cashback/Forex Bundle"),
    (r"\b(parents.*unsure|convince.*parents|talk to.*dad|family.*deciding)\b", -0.10, "Parent Trust / Approval Pending", "Trigger 3-Way Parent Reassurance Call + Verified Safety PDF"),
    (r"\b(just exploring|just browsing|next year|2028|not sure|haven't applied|drop.*plan)\b", -0.35, "Early / Low Commitment", "Route to Low-Touch Automated Cost Calculator Drip"),
    (r"\b(stop|not interested|unsubscribe|booked elsewhere|already booked)\b", -0.60, "Disqualified / Booked Elsewhere", "Mark Closed-Lost in CRM & Pause WABA Outreach"),
    (r"\b(visa.*rejected|visa delay|loan.*pending|bank.*loan)\b", -0.20, "Visa / Education Loan Dependency", "Cross-sell Education Loan Partner + Check Flexible Cancellation Terms"),
]

HOOK_BASE_SCORES: Dict[str, Tuple[float, str]] = {
    "booking_checkout_drop": (12.0, "Dropped at booking checkout form (highest intent hook)"),
    "property_page": (10.0, "Inquired directly from specific property page"),
    "compare_tool": (7.5, "Submitted inquiry via side-by-side property compare tool"),
    "city_listing_page": (5.0, "Inquired from general city/university listing page"),
    "cost_calculator": (4.0, "Entered funnel via Cost-of-Living / Rent Calculator"),
    "home_page": (2.5, "Generic home-page lead form submission"),
}

JOURNEY_SCORES: Dict[str, float] = {
    "Pre-Departure": 15.0,
    "CAS & Visa": 14.0,
    "Tuition Deposit Paid": 12.5,
    "University Selection / Offer": 9.0,
    "University Hunt": 5.0,
    "Profile Building": 2.0,
}

OFFER_BONUS: Dict[str, float] = {
    "Unconditional + Deposit Paid": 3.0,
    "Unconditional Offer": 2.0,
    "Conditional Offer": 0.5,
    "Applied / Shortlisting": -1.5,
    "Exploring": -3.0,
}


def analyze_text_signals(text: str) -> Dict[str, Any]:
    """Extract sentiment polarity, urgency triggers, blockers, and VAS opportunities."""
    if not text or not text.strip():
        return {
            "polarity": 0.0,
            "sentiment_label": "No Data",
            "urgency_hits": [],
            "blockers": [],
            "vas_recommendations": [],
        }

    lowered = text.lower()
    polarity = 0.05  # slight baseline for engaged conversation
    urgency_hits: List[str] = []
    blockers: List[str] = []
    vas_recs: List[str] = []

    for pattern, weight, label in POSITIVE_URGENCY_PATTERNS:
        if re.search(pattern, lowered):
            polarity += weight
            if label not in urgency_hits:
                urgency_hits.append(label)

    for pattern, weight, blocker_label, vas_label in FRICTION_OBJECTION_PATTERNS:
        if re.search(pattern, lowered):
            polarity += weight
            if blocker_label not in blockers:
                blockers.append(blocker_label)
            if vas_label not in vas_recs:
                vas_recs.append(vas_label)

    polarity = max(-1.0, min(1.0, round(polarity, 2)))
    if polarity >= 0.35:
        label = "Positive"
    elif polarity >= 0.10:
        label = "Constructive"
    elif polarity >= -0.15:
        label = "Neutral / Cautious"
    else:
        label = "Negative / Disengaged"

    return {
        "polarity": polarity,
        "sentiment_label": label,
        "urgency_hits": urgency_hits,
        "blockers": blockers,
        "vas_recommendations": vas_recs,
    }


def score_lead(lead: LeadInput) -> Dict[str, Any]:
    """Compute explainable multi-channel intent score and action plan."""
    reasons: List[str] = []
    attribution: List[Dict[str, Any]] = []

    # --- 1. Web / App Traction (0 - 35 pts) ---
    hook_score, hook_reason = HOOK_BASE_SCORES.get(
        lead.inquiry_hook, (4.0, f"Inquiry hook: {lead.inquiry_hook}")
    )
    reasons.append(hook_reason)
    attribution.append({
        "channel": "Web / App",
        "factor": "Inquiry Hook",
        "points": round(hook_score, 1),
        "detail": hook_reason,
    })

    views_score = min(9.0, lead.property_page_views * 1.8)
    if lead.property_page_views >= 3:
        reasons.append(f"Repeat intent: viewed {lead.top_property} / property pages {lead.property_page_views}x")
    attribution.append({
        "channel": "Web / App",
        "factor": f"Property Views ({lead.property_page_views}x)",
        "points": round(views_score, 1),
        "detail": f"Viewed {lead.unique_properties_viewed} unique properties ({lead.time_spent_minutes:.1f}m dwell)",
    })

    dwell_score = min(6.0, (lead.time_spent_minutes / 20.0) * 6.0)
    action_score = min(
        8.0,
        lead.shortlisted_count * 1.5
        + lead.virtual_tour_clicks * 2.5
        + (3.0 if lead.checkout_abandoned else 0.0),
    )
    if lead.checkout_abandoned:
        reasons.append("High-intent drop-off: started booking checkout flow")
    attribution.append({
        "channel": "Web / App",
        "factor": "Dwell, Shortlists & Tours",
        "points": round(dwell_score + action_score, 1),
        "detail": f"{lead.shortlisted_count} shortlists, {lead.virtual_tour_clicks} tours"
        + (", checkout started" if lead.checkout_abandoned else ""),
    })

    web_score = round(min(35.0, hook_score + views_score + dwell_score + action_score), 1)

    # --- 2. Call Conversation Sentiment & Signals (0 - 25 pts) ---
    call_nlp = analyze_text_signals(lead.call_transcript)
    if lead.call_count == 0 or not lead.call_transcript.strip():
        call_score = 4.0 if lead.call_count == 0 else 6.0
        call_nlp["sentiment_label"] = "No Connect Yet" if lead.call_count == 0 else "Logged / No Transcript"
        attribution.append({
            "channel": "Calls",
            "factor": "Call Connect Baseline",
            "points": call_score,
            "detail": call_nlp["sentiment_label"],
        })
    else:
        connect_pts = min(7.0, lead.call_count * 2.0 + min(4.0, lead.call_duration_mins / 2.5))
        sentiment_pts = max(0.0, (call_nlp["polarity"] + 0.4) * 10.5)
        trigger_pts = min(5.0, len(call_nlp["urgency_hits"]) * 1.8)
        call_score = round(min(25.0, connect_pts + sentiment_pts + trigger_pts), 1)
        if call_nlp["urgency_hits"]:
            reasons.append(f"Call signals: {', '.join(call_nlp['urgency_hits'][:2])}")
        attribution.append({
            "channel": "Calls",
            "factor": f"Call NLP ({call_nlp['sentiment_label']})",
            "points": call_score,
            "detail": f"{lead.call_count} call(s), {lead.call_duration_mins:.1f}m; "
            + (", ".join(call_nlp["urgency_hits"][:2]) if call_nlp["urgency_hits"] else "general inquiry"),
        })

    # --- 3. WhatsApp (Meta WABA) Engagement & Sentiment (0 - 25 pts) ---
    waba_nlp = analyze_text_signals(lead.waba_chat_log)
    if lead.waba_messages_sent == 0 and not lead.waba_chat_log.strip():
        waba_score = 2.0
        attribution.append({
            "channel": "Meta WABA",
            "factor": "No WABA Activity",
            "points": waba_score,
            "detail": "Awaiting WhatsApp engagement",
        })
    else:
        reply_ratio = (
            min(1.0, lead.waba_replies_received / max(1, lead.waba_messages_sent))
            if lead.waba_messages_sent > 0
            else 0.5
        )
        latency_pts = 5.0 if lead.waba_avg_reply_mins <= 15 else (3.5 if lead.waba_avg_reply_mins <= 60 else 1.5)
        engagement_pts = reply_ratio * 5.5 + min(3.5, lead.waba_carousel_clicks * 1.5) + latency_pts
        waba_sent_pts = max(0.0, (waba_nlp["polarity"] + 0.35) * 9.0)
        waba_score = round(min(25.0, engagement_pts + waba_sent_pts), 1)
        if lead.waba_replies_received > 0 and lead.waba_avg_reply_mins <= 20:
            reasons.append(f"Fast WABA responsiveness (~{int(lead.waba_avg_reply_mins)} min avg reply)")
        if waba_nlp["urgency_hits"]:
            reasons.append(f"WABA intent cues: {', '.join(waba_nlp['urgency_hits'][:2])}")
        attribution.append({
            "channel": "Meta WABA",
            "factor": f"WABA Engagement & NLP ({waba_nlp['sentiment_label']})",
            "points": waba_score,
            "detail": f"{lead.waba_replies_received}/{lead.waba_messages_sent} replies (~{int(lead.waba_avg_reply_mins)}m avg), {lead.waba_carousel_clicks} carousel clicks",
        })

    # --- 4. CRM & Study-Abroad Readiness (0 - 15 pts) ---
    base_journey = JOURNEY_SCORES.get(lead.journey_stage, 5.0)
    offer_adj = OFFER_BONUS.get(lead.offer_status, 0.0)
    crm_score = round(max(1.0, min(15.0, base_journey + offer_adj)), 1)
    reasons.append(f"Journey milestone: {lead.journey_stage} ({lead.offer_status})")
    attribution.append({
        "channel": "CRM Milestone",
        "factor": lead.journey_stage,
        "points": crm_score,
        "detail": f"Offer status: {lead.offer_status} (intake {lead.intake})",
    })

    total_score = round(min(100.0, web_score + call_score + waba_score + crm_score), 1)

    # Combine blockers & sentiment across channels
    all_blockers = list(dict.fromkeys(call_nlp["blockers"] + waba_nlp["blockers"]))
    all_vas = list(dict.fromkeys(call_nlp["vas_recommendations"] + waba_nlp["vas_recommendations"]))
    combined_polarity = round((call_nlp["polarity"] + waba_nlp["polarity"]) / 2.0, 2)

    if "Disqualified / Booked Elsewhere" in all_blockers:
        total_score = min(total_score, 18.0)

    # --- Bucket Classification (Exact 4 Buckets: High, Medium, Potential, Low) ---
    if "Disqualified / Booked Elsewhere" in all_blockers:
        bucket = "Low"
    elif total_score >= 74 or (total_score >= 66 and lead.checkout_abandoned and combined_polarity >= 0.2):
        bucket = "High"
    elif total_score >= 50:
        bucket = "Medium"
    elif total_score >= 30 or (lead.journey_stage in {"University Selection / Offer", "Tuition Deposit Paid"} and combined_polarity >= 0):
        bucket = "Potential"
    else:
        bucket = "Low"

    # Aggregated sentiment label
    if combined_polarity >= 0.30:
        agg_sentiment = "Positive"
    elif combined_polarity >= 0.08:
        agg_sentiment = "Constructive"
    elif combined_polarity >= -0.12:
        agg_sentiment = "Neutral"
    else:
        agg_sentiment = "Negative"

    # --- Next Best Action & Auto-Drafted WABA Message ---
    first_name = lead.student_name.split()[0]
    if bucket == "High":
        sla = "< 15 mins (Priority Ring)"
        next_action = (
            f"Immediate 1:1 counselor call + confirm {lead.top_property} availability, "
            f"guarantor/installment eligibility, and cancellation terms before sending booking link."
        )
        if "Needs UK Guarantor" in all_blockers:
            draft_waba = (
                f"Hi {first_name}! Great speaking with you about {lead.target_university}. "
                f"Let me check {lead.top_property}'s actual guarantor requirements, installment options, "
                f"and cancellation/hold terms and confirm the available options for you."
            )
        else:
            draft_waba = (
                f"Hi {first_name}! Since your {lead.target_university} offer is on track for {lead.intake}, "
                f"let me check live availability, deposit/installment options, and cancellation terms at "
                f"{lead.top_property} (around £{lead.budget_gbp_week}/wk) and share your viewing & booking link."
            )
    elif bucket == "Medium":
        sla = "< 2 hours (WABA + Call)"
        next_action = (
            f"Send 3-property {lead.target_city} WABA carousel around £{lead.budget_gbp_week}/wk "
            f"(subject to property terms & availability) + schedule 15-min video walkthrough."
        )
        draft_waba = (
            f"Hi {first_name}! Based on your shortlist near {lead.target_university}, "
            f"I've selected 3 PBSA options (including {lead.top_property}) around your £{lead.budget_gbp_week}/wk budget. "
            f"Let me confirm each property's actual utility inclusions, commute, and tenancy terms, tap below to pick a virtual tour slot!"
        )
    elif bucket == "Potential":
        sla = "Automated WABA Journey Drip"
        next_action = (
            f"Enroll in Offer-Milestone WABA Drip; set CRM webhook to escalate to High "
            f"once {lead.target_university} offer turns Unconditional."
        )
        draft_waba = (
            f"Hi {first_name}! Congrats on progressing with {lead.target_university} for {lead.intake}. "
            f"While you finalize your offer and documents, let me check which nearby properties offer flexible "
            f"cancellation, guarantor, and installment terms and keep you updated ahead of key housing timelines."
        )
    else:
        sla = "Low-Touch Broadcast Only"
        next_action = (
            "Keep on automated monthly Cost-of-Living & Study Abroad newsletter; "
            "do not allocate manual counselor dialing hours."
        )
        draft_waba = (
            f"Hi {first_name}, here is our {lead.target_city} Student Living Cost & Campus Commute Guide for {lead.intake}. "
            f"Reply with your shortlisted university anytime and our student housing team will share relevant options!"
        )

    # Default VAS cross-sell based on stage if none triggered by objections
    if not all_vas:
        if lead.journey_stage in {"CAS & Visa", "Pre-Departure"}:
            all_vas = ["Forex Fee-Free Rent Transfer", "London Airport Pickup + Bedding Kit"]
        elif lead.journey_stage == "Tuition Deposit Paid":
            all_vas = ["Check Guarantor / Installment Eligibility", "Student Bank Account & SIM"]
        else:
            all_vas = ["Cost-of-Living & Education Loan Check"]

    return {
        **lead.model_dump(),
        "total_score": total_score,
        "intent_bucket": bucket,
        "aggregated_sentiment": agg_sentiment,
        "combined_polarity": combined_polarity,
        "channel_scores": {
            "web_app": web_score,
            "calls": call_score,
            "whatsapp_waba": waba_score,
            "crm_journey": crm_score,
        },
        "channel_max": {
            "web_app": 35,
            "calls": 25,
            "whatsapp_waba": 25,
            "crm_journey": 15,
        },
        "call_sentiment": call_nlp["sentiment_label"],
        "waba_sentiment": waba_nlp["sentiment_label"],
        "urgency_signals": list(dict.fromkeys(call_nlp["urgency_hits"] + waba_nlp["urgency_hits"])),
        "blockers": all_blockers,
        "vas_opportunities": all_vas,
        "reasons": reasons[:5],
        "score_attribution": attribution,
        "sla": sla,
        "next_best_action": next_action,
        "draft_waba_reply": draft_waba,
    }
