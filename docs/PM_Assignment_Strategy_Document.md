# University Living - Product Management Assignment
## Study Abroad Journey, Meta WABA Conversion Engine & AI Aggregated Lead Intent Platform

**Prepared by:** Manivardhan Woonna (B.Tech CSE, NIT Raipur)  
**Submitted to:** Shailendra Gupta & University Living Product Team  

---

## Executive Summary

University Living operates in a **high-ticket, high-trust B2B2C marketplace** (typically **$8,000–$10,000+/year** per student housing lease across global markets, scaling higher in prime Zone 1 London areas such as Bloomsbury). Because students and their parents take weeks or months between first inquiry and final booking, and because inbound leads arrive across dozens of web hooks, phone calls, and WhatsApp threads, counselor bandwidth is easily wasted on low-intent browsers while high-intent students drop off silently over guarantor, installment, or visa anxieties.

This deliverable pairs a **working full-stack MVP** (`backend/` + `frontend/`) with a **product strategy** across all three assignment pillars:
1. **Business & Study Abroad Domain (UCL London PG - Sep '27 Intake):** Exact mapping of the 6-stage student journey, pinpointing where passive browsing starts vs. where high-intent accommodation conversion spikes.
2. **Meta WABA Multi-Agent Growth Architecture (DoubleTick + AiSensy):** How official WhatsApp Business API workflows compress speed-to-lead to `< 60 seconds`, nurture long-cycle trust, recover abandoned checkouts, and cross-sell Value-Added Services (VAS).
3. **Lead Intent & Sales Command Center (Working MVP):** An explainable 0–100 **rule-based scoring and keyword/lexicon NLP engine** combining simulated **Web/App traction + Call transcripts + Meta WABA chats + CRM milestones** to classify every lead into **`High`**, **`Medium`**, **`Potential`**, or **`Low`** with recommended counselor SLAs and template-drafted WhatsApp replies (LLM semantic extraction planned for production).

---

## Part 1: Business Model & Study Abroad Student Journey (UCL London PG)

### 1.1 How University Living Wins & Monetizes
- **Model:** Free for students ([universityliving.com](https://www.universityliving.com)); earns a **B2B referral/commission fee** from Purpose-Built Student Accommodation (PBSA) operators and verified landlords per confirmed booking (exact partner rates are confidential under NDA; **for ROI modeling in this assignment, we use an illustrative 6–10% assumption, defaulting to 8%**).
- **Ticket Size & Pricing Context:** As noted in the interview brief, annual student housing spend typically sits around **$8,000–$10,000+/year** across global markets. In prime Zone 1 London (Bloomsbury/King's Cross), operator & marketplace listings **checked on 2 Dec 2026** show room-category-dependent weekly bands:
  - *iQ Bloomsbury* (~3–5 min walk to UCL): standard/en-suite rooms starting around **£621+/week** (studios/premium tiers higher; checked **2 Dec 2026** via [University Living - iQ Bloomsbury](https://www.universityliving.com/united-kingdom/london/property/iq-bloomsbury) and [iQ Bloomsbury](https://www.iqstudentaccommodation.com/london/bloomsbury)).
  - *Scape Bloomsbury* (~2 min walk to UCL): twin/shared options around **£275–£340/person/week** and standard studios/apartments around **£571–£645+/week** (checked **2 Dec 2026** via [Scape Bloomsbury](https://scape.com/en-gb/student-accommodation/london/bloomsbury)).
  - *Chapter King's Cross* (~20 min walk / ~10 min tube to UCL; primarily Studios & 1-Bedroom Apartments): indicative listings around **£337–£564+/week** depending on studio/apartment tier and lease term (checked **2 Dec 2026** via [Chapter King's Cross](https://www.chapter-living.com/properties/kings-cross/) and [University Living - Chapter King's Cross](https://www.universityliving.com/united-kingdom/london/property/chapter-kings-cross)).
  - Zone 2/3 London and regional UK cities commonly offer **£190–£400/week** tiers. *(Note: All prices above are indicative benchmarks from listings checked **2 Dec 2026**; exact room categories, lease lengths, and current live availability must be verified directly on the live listing pages before presenting factual quotes to students.)*
- **Decision Unit:** Dual-stakeholder decision, the **student** evaluates commute, room type, and social vibe, while **parents** act as financial signers focused on safety, verified landlords, transparent utility inclusions, and refund/installment terms.
- **Ancillary VAS LTV Expansion:** Beyond rent commission, University Living monetizes Value-Added Services once trust is established: **Guarantor services, Student Forex / rent remittance, Education loans, Airport transfers, Room/bedding kits, and UK SIM/bank setup** ([universityliving.com](https://www.universityliving.com)).

### 1.2 End-to-End Student Journey: UCL London PG (September 2027 Intake)
*Important Timeline Note: The dates below apply **historical UCL & UKVI cycle patterns** as an illustrative planning model for September 2027, they are **not confirmed official 2027/28 deadlines**. Exact 2027/28 application opening, deposit, and housing cutoff dates must be verified once UCL publishes its official 2027/28 entry calendars ([ucl.ac.uk/prospective-students/graduate](https://www.ucl.ac.uk/prospective-students/graduate), [ucl.ac.uk/accommodation/prospective-students](https://www.ucl.ac.uk/accommodation/prospective-students)). Search-intensity percentages are PM estimates.*

| Stage | Illustrative Window | Student Academic & Admin Milestones (Historical Reference) | Accommodation Mindset & Search Intensity (Est.) | University Living Touchpoint & Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **1. Profile Building** | Jun – Sep 2026 *(est.)* | IELTS/GRE prep, SOP/LOR drafting, evaluating UK vs. US ROI | **0–10% (Awareness):** Not looking for rooms; checks macro London living costs. | Cost-of-Living Calculator, SEO city guides. *Do not spend counselor calling time here.* |
| **2. University Hunt & Applications** | Oct 2026 – Jan 2027 *(est.)* | Historically UCL PG portals open in autumn/October on rolling admissions ([ucl.ac.uk/prospective-students/graduate](https://www.ucl.ac.uk/prospective-students/graduate)) | **15–25% (Passive Exploration):** Checks Bloomsbury vs. Zone 2 rent bands. | Home-page / city-listing inquiry hooks; tag intake & target city in CRM. |
| **3. University Selection & Offers** | Jan – Apr 2027 *(est.)* | Receives Conditional / Unconditional offers on Portico; checks UCL's historical **30 June** international PG housing priority deadline ([ucl.ac.uk/accommodation/prospective-students](https://www.ucl.ac.uk/accommodation/prospective-students)) | **55–65% (ACTIVE HUNT STARTS):** Compares 3–5 PBSAs near UCL and reviews cancellation/refund terms. | Property Compare tool, Wishlist, Virtual Tours, property-specific cancellation terms on WABA. |
| **4. Tuition Deposit & Payment** | Apr – Jun 2027 *(est.)* | Satisfies offer conditions, accepts firm offer on Portico & pays tuition deposit (where required) | **90–100% (PEAK CONVERSION SPIKE):** Destination is locked. Parents & students rush to secure rooms before prime stock sells out. | Booking checkout, `< 15 min` priority counselor ring, 3-way parent video tour, installment/guarantor verification. |
| **5. CAS & UK Student Visa** | Jun – Aug 2027 *(est.)* | UCL issues CAS after Unconditional Firm + deposit + Portico check; UK Student Visa opens up to **6 months** prior, ~**3 weeks** standard outside-UK decision ([gov.uk/student-visa](https://www.gov.uk/student-visa)) | **80–90% (Urgency + VAS Window):** Late applicants panic-book; booked students need tenancy docs + Forex transfer. | Instant digital tenancy docs, Forex fee-free rent transfer cross-sell. |
| **6. Final Travel & Settling In** | Sep 2027 *(est.)* | Books flights, arrives at Heathrow, completes UCL induction | **Post-Booking Execution:** Focus shifts to arrival logistics & essentials. | Heathrow airport pickup, bedding/kitchen kit bundle, city student community group. |

> **Key PM Insight:** Accommodation hunting **starts meaningfully when offers arrive (Stage 3)**, **spikes sharply right after the university tuition deposit is paid (Stage 4)**, and hits a **second urgency wave during CAS/Visa (Stage 5)** before late-summer inventory narrows.

### 1.3 Historical Reference Sources vs. Unconfirmed 2027 Dates & Assumptions
- **Historical & Official Reference Sources:**
  - **UCL Graduate Admissions ([UCL Prospective Graduate Students](https://www.ucl.ac.uk/prospective-students/graduate)):** Historical reference for autumn/October postgraduate application opening and rolling admissions; **September 2027 exact opening/closing dates are not yet published and must be confirmed**.
  - **UCL Accommodation ([UCL Prospective Students Accommodation](https://www.ucl.ac.uk/accommodation/prospective-students)):** Historically, new full-time international PG applicants must submit their UCL housing application by **30 June** in their year of entry to be prioritised; **2027 eligibility and cutoff dates must be confirmed once published**.
  - **UK Student Visa ([GOV.UK Student Visa](https://www.gov.uk/student-visa)):** Verified official rule, applicants outside the UK can apply up to **6 months** before their course starts, with ~**3 weeks** standard processing after biometrics.
  - **London PBSA Property Listings (checked 2 Dec 2026: [University Living - iQ Bloomsbury](https://www.universityliving.com/united-kingdom/london/property/iq-bloomsbury), [iQ Bloomsbury](https://www.iqstudentaccommodation.com/london/bloomsbury), [Scape Bloomsbury](https://scape.com/en-gb/student-accommodation/london/bloomsbury), [Chapter King's Cross](https://www.chapter-living.com/properties/kings-cross/), [University Living - Chapter King's Cross](https://www.universityliving.com/united-kingdom/london/property/chapter-kings-cross)):** Central Bloomsbury/King's Cross Zone 1 benchmarks (*iQ Bloomsbury* standard/en-suite from ~£621+/wk; *Scape Bloomsbury* twin/shared ~£275–£340/wk, studios/apartments ~£571–£645+/wk; *Chapter King's Cross* studios/apartments ~£337–£564+/wk depending on tier & lease length) vs. lower Zone 2/3 and regional UK bands (~£190–£400/wk), alongside the **$8,000–$10,000+/year** interview brief benchmark. **Actual room prices, room categories, and live availability must always be reconfirmed directly on the live listing pages before quoting.**
- **Explicit Modeling Assumptions (Hypothetical Targets - Not Actual University Living Figures):**
  - **B2B Commission Rate (6–10%, default 8%):** **Illustrative modeling assumption** (not an established industry benchmark or actual University Living contractual rate; partner agreements are confidential under NDA).
  - **Funnel Conversion, Tooling Cost & Playbook Uplift Assumptions (`3.2% → 5.1%`, `~$1,200/mo` WABA/tooling cost, `$85/booking` VAS bonus, `+38%`, `2.4x`, `+26%`, `+22%`):** **Illustrative modeling assumptions and hypothetical targets, not confirmed University Living operating costs or measured results.** Parameterized in Tab 2 so University Living's growth team can plug in internal actuals.
  - **Rule-Based Scoring Weights (`35 / 25 / 25 / 15`) & Thresholds (`74 / 50 / 30`):** **Initial product hypotheses** using rule-based scoring and keyword/lexicon NLP for MVP explainability, not assumed to be optimal. In production, both weights and bucket cutoffs must be calibrated against actual historical booking outcomes via Logistic Regression / XGBoost.

---

## Part 2: Meta WhatsApp Business API (WABA) Sales-Conversion Engine

### 2.1 Why 1-to-1 WhatsApp Fails at Scale vs. Meta WABA
Manual 1-to-1 WhatsApp on personal counselor phones leads to unlogged conversations, slow lead response (4–18 hours), lost context when an agent is unavailable, and zero automated journey nurturing.

### 2.2 Complementary Stack: DoubleTick + AiSensy
- **DoubleTick (Sales Floor & Mobile CRM):** Best for **multi-agent shared inbox**, sticky agent assignment (same counselor owns the student across weeks), mobile-first counselor replies, ticket SLA breach alerts, room catalog sharing, and 2-way CRM sync.
- **AiSensy (Lifecycle Automation & Growth Marketing):** Best for **Click-to-WhatsApp Ads (CTWA)**, segmented bulk/milestone drips (e.g., *"UCL June 30 Halls Deadline Reminder"*), WhatsApp Flows (in-chat budget/intake forms), and post-booking VAS broadcasts.

### 2.3 Four High-Impact Conversion Playbooks (Simulated in MVP Tab 2)
> **Property-Specific Terms Note:** References in sample messages to *"No-Visa-No-Pay" protection*, *all bills included*, *guarantor/installment options*, and *room availability or pricing* are illustrative examples only, actual eligibility, inclusions, cancellation protection, and rent depend on each individual PBSA property's tenancy contract and live inventory.

1. **Property-Page Instant Concierge (`< 60s` SLA):** Triggered when a student submits an inquiry on a specific PBSA (e.g., *iQ Bloomsbury*). Bot captures room type & budget via interactive buttons, sends a 3-property carousel, and hot-transfers to the UK Desk Shared Inbox.
2. **Offer-to-Deposit Journey Drip:** Keeps early Conditional Offer leads warm every 14–21 days with non-pushy value (Parent Safety PDF, Cost Breakdown) and a 1-tap milestone check-in (*"Got Unconditional / Paid Deposit?"*) that immediately escalates hot leads to a human counselor.
3. **Checkout-Drop & Objection Recovery:** Fires 20 minutes after booking-checkout abandonment. Asks 1 frictionless multiple-choice question (*Need UK Guarantor / Want Installment Plan / Waiting on Visa / Price*), tags the CRM blocker, and equips the counselor with the exact counter-offer (subject to property terms).
4. **Post-Booking VAS Monetization:** Routes confirmed bookings from the Housing Counselor to the VAS Desk on the **same verified WABA brand thread** to cross-sell Forex rent transfers, airport pickups, and bedding kits.

### 2.4 WhatsApp Consent, Meta Compliance & Student Data Protection *(Target Production Design Requirements)*
> **Implementation Status:** The controls below are **target production design requirements** (documented for live rollout and illustrated in the Tab 2 simulator); they are **not live-connected** to Meta WABA, DoubleTick/AiSensy accounts, or a production CRM in this MVP.

- **Explicit Student Opt-In Before Promotional Outreach:** Website inquiry forms, Cost-of-Living calculators, and Click-to-WhatsApp Ads must capture explicit WhatsApp consent (`whatsapp_opt_in = true` with timestamp and source stored in CRM) before triggering promotional or drip campaigns.
- **Meta-Approved Message Templates & 24-Hour Window:** Any business-initiated message sent outside Meta's 24-hour customer-care window must use a **Meta-approved Utility or Marketing template** (managed and audited inside DoubleTick / AiSensy).
- **One-Tap Opt-Out & Suppression:** Every automated drip/promotional message includes a clear opt-out control (e.g., *"Reply STOP to opt out"* or quick-reply unsubscribe button) that immediately sets `waba_opted_out = true` in CRM and halts all automated sequences.
- **Protection of Student Contact Information (PII):** Multi-agent shared inboxes enforce Role-Based Access Control (RBAC) so counselors only access assigned-region threads, student phone numbers/documents are encrypted at rest and masked in analytics views, and retention aligns with GDPR / India DPDP obligations.

---

## Part 3: Rule-Based & Lexicon NLP Lead Intent Platform (Working MVP; LLM Planned)

### 3.1 Multi-Channel Signal Aggregation Architecture
Instead of treating all leads equally, the AI Intent Engine ingests four real-time streams into a unified **0–100 Lead Intent Score**:

1. **Web / App Platform Traction (0–35 pts):**
   - **Inquiry Hook Hierarchy:** Booking Checkout Drop (12) > Specific Property Page (10) > Compare Tool (7.5) > City Listing Page (5) > Cost Calculator (4) > Home Page (2.5).
   - **Behavioral Depth:** Repeat views of the same property, total dwell time, shortlist additions, and virtual tour clicks.
2. **Call Conversation NLP & Sentiment (0–25 pts):**
   - Extracts **positive urgency cues** (*"tuition deposit paid"*, *"CAS issued"*, *"parents ready to pay"*, *"installment plan"*) and **friction/objections** (*"no UK guarantor"*, *"awaiting conditional offer"*, *"booked university halls"*).
3. **Meta WABA Chat Engagement & Sentiment (0–25 pts):**
   - Combines reply ratio, **response latency** (`<= 15 mins` signals high intent), carousel clicks, and commercial keyword intent (*"tenancy agreement"*, *"holding deposit"*, *"distance to UCL"*).
4. **CRM & Journey Milestone Readiness (0–15 pts):**
   - Weights `Pre-Departure` / `CAS & Visa` / `Tuition Deposit Paid` highest, with positive/negative adjustments for `Unconditional` vs. `Exploring` status.

#### Why `35 / 25 / 25 / 15`? (Channel Weighting Rationale)
- **Web / App (35 pts - Highest Weight):** Behavioral telemetry happens in real time before any human call connects. Capturing the exact entry hook (Checkout Drop vs. Home Page), repeat property views, and virtual tour clicks is the strongest early discriminator of purchase intent.
- **Call Conversations (25 pts):** Voice calls uncover high-value qualitative context (parent financial approval, tuition deposit paid, UK guarantor/loan blockers). Weighted at 25 rather than higher so leads who haven't picked up a phone call yet aren't unfairly penalized.
- **Meta WABA Engagement (25 pts):** Weighted equally with Calls because international students frequently prefer asynchronous WhatsApp over unscheduled international calls. Reply speed (`<= 15m`), carousel engagement, and commercial questions (*installments, tenancy agreement*) strongly signal readiness.
- **CRM Milestone Readiness (15 pts):** Anchors the student's structural funnel stage (`Tuition Deposit Paid` vs. `Profile Building`) as a baseline multiplier, enough to elevate late-stage leads without overriding live behavioral drops or urgent chat/call intent. *(In Production Phase 2, these heuristic weights are recalibrated via Logistic Regression / XGBoost on actual closed-won bookings.)*

### 3.2 Actionable 4-Bucket Segmentation & Counselor SLAs

| Intent Bucket | Score / Rule | Counselor SLA | Automated & Human Action |
| :--- | :--- | :--- | :--- |
| **High** | `74–100` (or `66+` with checkout drop + positive sentiment) | **`< 15 mins` Priority Ring** | Dedicated senior counselor call + personalized booking link + guarantor/installment resolution. |
| **Medium** | `50–73` | **`< 2 hours` WABA + Call** | Send tailored 3-property carousel + book 15-min live virtual room tour with parents. |
| **Potential** | `30–49` (or Offer/Deposit stage with constructive sentiment) | **Automated WABA Drip** | Enroll in Offer-Milestone drip; auto-escalate via CRM webhook when offer turns Unconditional. |
| **Low** | `< 30` or Disqualified | **Low-Touch Broadcast Only** | Cost-of-living guides only; **suppress manual dialing** to protect counselor capacity. |

#### Threshold Selection (`74 / 50 / 30`) & Historical Calibration Plan
- **Why these initial heuristic cutoffs?**
  - **`74–100 (High)`:** No single channel can cross 74 alone (max sub-scores are 35 / 25 / 25 / 15), so reaching `High` requires corroborating signals across at least 2–3 channels (or `>= 66` with a booking-checkout drop + positive sentiment). This protects `< 15 min` counselor ring capacity for genuinely ready-to-book students.
  - **`50–73 (Medium)`:** Captures active evaluators who are strong on 1–2 channels (e.g., Unconditional Offer + active shortlisting) but still have friction (parent tour needed, Zone 2 budget match) before paying a holding deposit.
  - **`30–49 (Potential)`:** Isolates early or milestone-blocked leads (e.g., Conditional Offer awaiting final transcripts or loan approval) so they receive automated WABA milestone drips instead of manual outbound dialing.
  - **`< 30 (Low)`:** Keeps early-stage browsers (e.g., 2028 intake) and disqualified leads (`booked elsewhere`) off counselor dialers.
- **How thresholds are calibrated using real booking data (Production):**
  1. **Outcome Logging:** Join every lead's 4 channel sub-scores and timestamp at scoring time with actual **30-day Confirmed PBSA Booking (`1` / `0`)** labels in PostgreSQL/CRM.
  2. **Model Fitting & Probability Mapping:** Fit **Logistic Regression / XGBoost** with Platt or isotonic calibration to map raw scores into true booking probabilities `P(Booking)`.
  3. **Capacity-Constrained Cutoff Tuning:** Plot Precision–Recall / Lift curves against daily counselor dialing capacity so the `High` cutoff maximizes bookings per counselor-hour, and re-calibrate quarterly across peak vs. off-peak intake seasons.

### 3.3 MVP Scope Clarity & Production Roadmap (Tab 4 in App)
To maintain full engineering transparency:
- **Current Working MVP (Built & Verified):**
  - Uses **simulated multi-channel sample data** (and supports batch CSV upload/export) rather than live external webhooks.
  - Uses a **transparent, deterministic 4-channel weighted scoring model + domain-tuned regex/lexicon NLP engine** (`backend/scoring_engine.py`) with point-by-point score attribution and a consolidated **Student 360° Profile**.
  - Simulates Meta WABA / DoubleTick / AiSensy conversation flows and funnel ROI math.
- **Production Integration Roadmap (Phase 1 & Phase 2):**
  - **Phase 1 (Weeks 1–4 - Live Plumbing):** Connect Meta WABA Cloud API webhooks via **DoubleTick** (shared inbox) & **AiSensy** (milestone drips), stream web events from **Segment / GA4 / Mixpanel** into Redis, and sync bi-directionally with **LeadSquared / Zoho / HubSpot CRM** backed by **PostgreSQL**.
  - **Phase 2 (Weeks 4–8 - ML/LLM Upgrade):** Connect Telephony (**Exotel / Ameyo / Ozonetel**) + **Whisper ASR** for live call recording transcription, replace lexicon rules with **LLM semantic extraction**, and calibrate channel weights monthly via **XGBoost / Logistic Regression** against actual closed-won PBSA bookings.
