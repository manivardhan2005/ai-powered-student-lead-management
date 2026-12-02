"""Meta WhatsApp Business API (WABA) Playbooks & Conversion Uplift Simulator.

Demonstrates how platforms like DoubleTick (mobile-first sales CRM, multi-agent
shared inbox, ticket routing) and AiSensy (campaign drips, CTWA ads, WhatsApp Flows)
drive sales-conversion growth for University Living's high-ticket ($8k-$10k+/yr) PBSA model.
"""

from __future__ import annotations

from typing import Any, Dict, List
from pydantic import BaseModel


WABA_PLAYBOOKS: List[Dict[str, Any]] = [
    {
        "id": "property_hook_sla",
        "title": "1. Property-Page Instant Concierge (<60s SLA)",
        "platform_fit": "DoubleTick + Meta WABA Cloud API",
        "trigger": "Student submits inquiry on specific property page (e.g., iQ Bloomsbury, London)",
        "conversion_lever": "Speed-to-lead under 60s captures peak intent before student bounces to competitor portals (Amber / Casita).",
        "multi_agent_routing": "Auto-assigned to London PBSA Desk (Round-Robin + Sticky Agent ID). Supervisor alerted if SLA > 5 mins.",
        "expected_lift": "Hypothetical Target (Not Actual Result): +38% inquiry-to-qualified rate",
        "messages": [
            {
                "sender": "bot",
                "time": "T + 0:08s",
                "tag": "Simulated Meta Utility Template",
                "text": "[Simulated Flow] Hi Aarav! 👋 Thanks for checking *iQ Bloomsbury London* (~3–5 min walk to UCL) on University Living.\n\nTo check Sep 2027 room availability & eligible partner offers (illustrative example), confirm your budget tier:",
                "buttons": ["Zone 1 Walkable (£450–£650+/wk)", "Zone 2 Value (£290–£395/wk)", "Send Floor Plans"],
            },
            {
                "sender": "student",
                "time": "T + 0:42s",
                "tag": "Interactive Button Tap",
                "text": "Zone 1 Walkable (£450–£650+/wk)",
            },
            {
                "sender": "bot",
                "time": "T + 0:45s",
                "tag": "Simulated Dynamic Carousel + Flow",
                "text": "[Simulated Flow] Here are 3 illustrative UCL-commute options (source listings checked 2 Dec 2026):\n\n1️⃣ iQ Bloomsbury - En-suite from ~£621+/wk (~3–5 min walk)\n2️⃣ Scape Bloomsbury - Twin ~£275–£340/wk, Studio ~£571–£645+/wk (~2 min walk)\n3️⃣ Chapter King's Cross - Studios/Apts ~£337–£564+/wk (~20 min walk / ~10 min tube)\n\n*Note: Pricing, 'No-Visa-No-Pay', and all-bills-included terms vary by individual property & live availability.*",
                "buttons": ["Book 15-min Video Tour", "Talk to London Expert"],
            },
            {
                "sender": "student",
                "time": "T + 1:18m",
                "tag": "High-Intent Reply",
                "text": "I paid my UCL tuition deposit yesterday! Can my dad join a video tour and do they accept international guarantors?",
            },
            {
                "sender": "agent",
                "time": "T + 2:10m",
                "tag": "Multi-Agent Shared Inbox (Riya S. - UK Senior Counselor)",
                "text": "[Simulated Flow] Congrats on UCL, Aarav! 🎉 I'm Riya, your London housing advisor. Select properties support split installments or verified guarantor partners (subject to each property's actual tenancy terms & availability). In production, a counselor would share an actual calendar link for a family video tour (this Zoom invite example is simulated, not a live booking).",
                "crm_event": "Simulated Rule Score jumped 64 (Medium) -> 89 (High). Tagged: [Deposit Paid] [Guarantor VAS].",
            },
        ],
    },
    {
        "id": "offer_journey_drip",
        "title": "2. High-Ticket Journey Drip (Offer -> Tuition Deposit -> Visa)",
        "platform_fit": "AiSensy Drip Campaigns + CRM Webhook",
        "trigger": "Student submits early inquiry during 'University Hunt' or 'Conditional Offer' stage",
        "conversion_lever": "Because $8k-$10k+/yr PBSA takes 3-10 weeks to close, milestone-synced nudges build parent trust instead of spamming.",
        "multi_agent_routing": "Bot handles early nurture; human counselor only rings when student taps 'Offer Unconditional' or clicks 3+ times.",
        "expected_lift": "Hypothetical Target (Not Actual Result): 2.4x dormant reactivation",
        "messages": [
            {
                "sender": "bot",
                "time": "Day 1 (Conditional Offer)",
                "tag": "Simulated AiSensy Segment: UCL Conditional",
                "text": "[Simulated Flow] Hi Meera! Congrats on your UCL MSc Business Analytics conditional offer 🎓. No rush to pay rent yet - here is an illustrative *UCL Bloomsbury Area & Rent Guide* so you & your parents can shortlist early.",
                "buttons": ["Download Parent Safety PDF", "Explore £260-£320/wk"],
            },
            {
                "sender": "bot",
                "time": "Day 21 (Pre-June 30 Alert)",
                "tag": "Simulated Marketing Template (Simulated Opt-In Flow)",
                "text": "[Simulated Flow] Quick check-in Meera! UCL's historical accommodation priority deadline is 30 June (confirm 2027 dates once published), and popular PBSAs near Euston fill quickly once offers turn unconditional. Where are you in your UCL journey?\n\nReply STOP anytime to opt out.",
                "buttons": ["Got Unconditional / Paid Deposit", "Still Waiting on Results", "STOP / Opt Out"],
            },
            {
                "sender": "student",
                "time": "Day 21 + 4m",
                "tag": "Milestone Trigger",
                "text": "Got Unconditional / Paid Deposit",
            },
            {
                "sender": "agent",
                "time": "Day 21 + 7m",
                "tag": "Simulated Escalation to High-Intent Queue (Arjun K.)",
                "text": "[Simulated Flow] Amazing news Meera! Moving your profile into our high-priority counselor follow-up queue (illustrative demo only, not an actual inventory reservation). Since you've paid your UCL deposit, let's check flexible-cancellation en-suites before peak CAS-week demand narrows availability (cancellation & visa terms vary by property). Would you like a callback?",
                "crm_event": "Simulated Rule Score: Potential -> High. Priority Call SLA activated.",
            },
        ],
    },
    {
        "id": "checkout_recovery",
        "title": "3. Checkout-Drop & Objection Recovery Bot",
        "platform_fit": "DoubleTick + Web Event Webhook",
        "trigger": "Student clicks 'Book Now' on website but abandons before paying holding deposit",
        "conversion_lever": "Addresses top 3 silent drop-off reasons (UK guarantor fear, full-year upfront payment anxiety, visa risk) inside WhatsApp.",
        "multi_agent_routing": "Shared inbox assigns to original counselor + attaches web session context (exact room & price viewed).",
        "expected_lift": "Hypothetical Target (Not Actual Result): +26% checkout recovery",
        "messages": [
            {
                "sender": "bot",
                "time": "T + 20 mins",
                "tag": "Simulated Abandoned Checkout Webhook",
                "text": "[Simulated Flow] Hi Kabir, noticed you paused while checking *Silver Studio at Chapter Spitalfields* (illustrative sample rate). Quick question - what held you back? (All replies stay private with your advisor):",
                "buttons": ["Need UK Guarantor Help", "Want Installment Plan", "Wait for Visa / CAS", "Price Too High"],
            },
            {
                "sender": "student",
                "time": "T + 24 mins",
                "tag": "Objection Captured -> CRM",
                "text": "Want Installment Plan",
            },
            {
                "sender": "agent",
                "time": "T + 27 mins",
                "tag": "Counselor Takeover (Sneha M.)",
                "text": "[Simulated Flow] Got it Kabir! For eligible properties (terms & availability vary by PBSA), you may be able to pay in termly installments using a guarantor partner instead of paying the full year upfront. Want me to check whether this room supports installments?",
                "crm_event": "Blocker tagged: [Installment Plan]. VAS Matched: [Guarantor Partner]. Score: 86 (High).",
            },
        ],
    },
    {
        "id": "post_booking_vas",
        "title": "4. Post-Booking VAS Monetization (Forex, Flights, Kits)",
        "platform_fit": "AiSensy + Multi-Department Agent Routing",
        "trigger": "CRM status updates to 'PBSA Booking Confirmed'",
        "conversion_lever": "Monetizes existing high-trust student relationship across non-housing ancillary streams (illustrative LTV expansion goal).",
        "multi_agent_routing": "Routes thread from Housing Counselor to VAS Desk (Forex / Loan / Travel specialist) seamlessly on the same official WABA brand number.",
        "expected_lift": "Hypothetical Target (Not Actual Result): +22% VAS attach rate",
        "messages": [
            {
                "sender": "bot",
                "time": "Booking + 2 Days",
                "tag": "Simulated Post-Booking Concierge",
                "text": "[Simulated Flow] Your London home at *Scape Bloomsbury* is confirmed! 🏠🇬🇧\n\nNext step before September travel: explore Student Forex options for GBP rent & tuition transfers (illustrative examples, such as ~₹28,000 in sample scenarios, are not guaranteed quotes and depend entirely on live exchange rates, transfer amount, and provider fees) + arrival transfer options.",
                "buttons": ["Check Illustrative Forex Quote", "Book Heathrow Pickup", "Order Bedding & Kitchen Kit"],
            },
            {
                "sender": "student",
                "time": "Booking + 2d 15m",
                "tag": "VAS Cross-Sell Intent",
                "text": "Check Illustrative Forex Quote",
            },
            {
                "sender": "agent",
                "time": "Booking + 2d 18m",
                "tag": "Simulated VAS Desk Specialist (Vikram R.)",
                "text": "[Simulated Flow] Hi! Vikram here from University Living Forex Desk. Here is an illustrative sample quote for your £4,200 PBSA installment showing how a student rate lock works. Sharing your KYC flow preview!",
                "crm_event": "Simulated VAS Pipeline Created: GBP 4,200 Forex Transfer.",
            },
        ],
    },
]


class UpliftInput(BaseModel):
    monthly_leads: int = 10000
    avg_booking_value_usd: float = 9500.0
    commission_rate_pct: float = 8.0
    baseline_contact_rate_pct: float = 42.0
    baseline_conversion_pct: float = 3.2
    waba_contact_lift_pct: float = 78.0
    waba_conversion_pct: float = 5.1


def simulate_waba_uplift(params: UpliftInput) -> Dict[str, Any]:
    """Compute baseline vs. WABA + AI Intent funnel economics."""
    base_contacted = round(params.monthly_leads * (params.baseline_contact_rate_pct / 100.0))
    base_bookings = round(params.monthly_leads * (params.baseline_conversion_pct / 100.0))
    rev_per_booking = params.avg_booking_value_usd * (params.commission_rate_pct / 100.0)
    base_revenue = round(base_bookings * rev_per_booking)

    waba_contacted = round(params.monthly_leads * (params.waba_contact_lift_pct / 100.0))
    waba_bookings = round(params.monthly_leads * (params.waba_conversion_pct / 100.0))
    # Illustrative modeling assumptions (not confirmed University Living operating figures)
    assumed_vas_bonus_per_booking_usd = 85.0
    assumed_monthly_tooling_cost_usd = 1200.0
    waba_revenue = round(waba_bookings * (rev_per_booking + assumed_vas_bonus_per_booking_usd))

    incremental_bookings = waba_bookings - base_bookings
    incremental_revenue = waba_revenue - base_revenue
    roi_multiple = round(incremental_revenue / assumed_monthly_tooling_cost_usd, 1)

    return {
        "inputs": params.model_dump(),
        "baseline": {
            "contacted_leads": base_contacted,
            "bookings": base_bookings,
            "monthly_commission_usd": base_revenue,
            "speed_to_lead": "4 - 18 hours (Email + Manual Dialer)",
        },
        "with_waba_ai": {
            "contacted_leads": waba_contacted,
            "bookings": waba_bookings,
            "monthly_commission_usd": waba_revenue,
            "speed_to_lead": "< 45 seconds (Automated WABA + Multi-Agent Routing)",
        },
        "impact": {
            "incremental_bookings": incremental_bookings,
            "incremental_monthly_revenue_usd": incremental_revenue,
            "conversion_lift_pct": round(
                ((params.waba_conversion_pct - params.baseline_conversion_pct) / max(0.1, params.baseline_conversion_pct))
                * 100,
                1,
            ),
            "estimated_roi_multiple": f"{roi_multiple}x",
            "assumed_monthly_tooling_cost_usd": assumed_monthly_tooling_cost_usd,
            "assumed_vas_bonus_per_booking_usd": assumed_vas_bonus_per_booking_usd,
            "roi_note": "Illustrative modeling assumption (~$1,200/mo WABA + tooling cost, $85/booking VAS uplift), not a confirmed University Living operating cost.",
        },
    }
