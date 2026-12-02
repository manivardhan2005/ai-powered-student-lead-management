# 5-Step Walkthrough Script (For Shailendra Gupta Review Call)

> **Delivery Note:** Keep it relaxed, conversational, and candid about what is simulated in this MVP vs. what connects in Production.

---

### Step 1: Start with the Business & Student Journey (Tab 1 · 2 mins)
- *Open **Tab 1 (`1. Domain & Journey`)**.*
- **What to say:**
  - "Hi Shailendra, I built a working 4-tab MVP to walk through all three parts of the assignment rather than just slides."
  - "Starting with University Living's business: a student housing lease is typically **$8,000–$10,000+/year**, and even higher in prime Zone 1 London areas like Bloomsbury, so **parents are co-decision-makers** and the conversion cycle spans weeks."
  - "On this UCL September '27 curve, modeled from UCL's historical Portico and June 30 accommodation priority cycle, though exact 2027/28 dates will need confirmation once UCL publishes them, housing intent is under 25% during **Profile Building** and **Applications**. The **active search starts at Stage 3** when offers roll in, and **conversion peaks right after Stage 4 (Tuition Deposit Paid)** into **CAS & Visa**."
  - "And our **Website Hook Matrix** shows why a booking checkout drop or specific property page inquiry carries far higher intent than a home-page form."

### Step 2: Demonstrate WhatsApp Automation (Tab 2 · 2 mins)
- *Switch to **Tab 2 (`2. Meta WABA Engine`)**.*
- **What to say:**
  - "For a high-ticket decision, 4–18 hour email callbacks lose leads. Using Meta WABA via **DoubleTick** (for the multi-agent shared inbox & sticky counselor routing) and **AiSensy** (for milestone drips & Click-to-WhatsApp flows) fixes that."
  - *Click **Play Next Step** through Playbook 1 (`Property-Page Instant Concierge`):*
    - "This is a simulated WABA conversation flow: within 8 seconds of a property-page inquiry, WABA qualifies budget tier (Zone 1 Bloomsbury ~£480–£620+/wk vs. Zone 2 ~£290–£395/wk) and sends an illustrative 3-property carousel, noting explicitly that availability, pricing, bills, guarantor, and 'No-Visa-No-Pay' protection always depend on the individual property's actual terms."
    - "On governance: promotional drips require explicit student opt-in, Meta-approved templates, a one-tap `STOP` opt-out synced to CRM suppression, and RBAC/encrypted PII protection, these are **target production design requirements** documented in our architecture, not live Meta WABA connections in this MVP."
  - "The **Funnel Uplift Simulator** on the right uses **illustrative assumptions, not actual University Living internal figures**, such as an assumed **6–10% commission (8% default)** and an illustrative **3.2% to 5.1% conversion uplift** to let your team test sensitivity with your own numbers."

### Step 3: Demonstrate AI Lead Scoring - Potential → High Transition (Tab 3 · 3 mins)
- *Switch to **Tab 3 (`3. AI Lead Intent MVP`)**.*
- **What to say:**
  - "First, to be completely transparent: as noted in the yellow banner, the sample leads, WhatsApp chats, call transcripts, and web events in this MVP are **simulated sample inputs** scored live by a **rule-based scoring engine and keyword/lexicon NLP** (with LLM integration planned for production)."
  - "Every lead is scored 0–100 across 4 channels, and here is **why we weighted them 35 / 25 / 25 / 15**: **Web/App gets 35** because real-time actions like checkout drops and repeat property views are the earliest objective intent signal; **Calls (25) and WABA (25)** carry equal weight because students who skip phone calls often show high intent on WhatsApp; and **CRM Milestone (15)** anchors admission readiness without overpowering live behavioral urgency."
  - "Both our channel weights (`35 / 25 / 25 / 15`) and bucket thresholds (**High 74–100, Medium 50–73, Potential 30–49, Low < 30**) are **initial product hypotheses** rather than assumed optimal: `74+` ensures no single channel triggers a `High` priority call on its own, and in production we would calibrate both weights and cutoffs quarterly against 30-day confirmed booking outcomes using Logistic Regression/XGBoost and counselor capacity curves."
  - *Click **`▶ Demo: Potential → High Transition`** at the top right (or select `Neha Kulkarni`, a `Potential` UCL lead):*
    - "Look at Neha Kulkarni before: she had a UCL conditional offer and an education loan pending, so she was **`Potential`**, meaning we nurture her automatically via WABA without burning counselor calling time."
    - "When we trigger her paying her **UCL tuition deposit**, dropping at checkout, and expressing readiness to book on WhatsApp, her score jumps from **34.3 (`Potential`) to 98.3 (`High`)**."
    - *(Important to state clearly):* "Note that this is a **simulated scenario** showing how our rule-based scoring responds to milestone signals, not a live prediction of actual student booking behavior."

### Step 4: Show the Consolidated Student 360° Result & Point Explainability (Tab 3 · 1.5 mins)
- *Point to the Inspector Panel on the right for Neha:*
  - "**Point-by-Point Explainability:** The counselor doesn't just see a black-box label, they see exact point attributions (`+12.0 Checkout Drop Hook`, `+9.0 Property Views`, `+Call NLP Positive`, `+15.0 Tuition Deposit Milestone`)."
  - "**Consolidated Student 360° Profile:** Website activity, CRM offer status, Call summary, and WhatsApp chat are unified in one view."
  - "**Immediate Action:** SLA upgrades to **`< 15 mins` Priority Ring**, blockers & VAS cross-sells are tagged, and an **auto-drafted personalized WhatsApp reply** is ready in one click."
  - "We can also upload any CRM/Kaggle CSV via **Upload CSV** to batch-score leads."

### Step 5: Explain Future Production Integrations (Tab 4 · 1.5 mins)
- *Switch to **Tab 4 (`4. MVP vs. Production`)**.*
- **What to say:**
  - "Finally, to be completely clear on architecture: this MVP uses **simulated sample inputs and a deterministic/lexicon NLP scoring engine**, live WhatsApp, website tracking, call recording, and CRM APIs are planned production integrations rather than live connections today."
  - "In Phase 1, we wire live **DoubleTick/AiSensy WABA webhooks**, **Segment/GA4 website clickstreams**, and **LeadSquared/Zoho CRM + PostgreSQL**."
  - "In Phase 2, we connect **Telephony ASR (Whisper/Exotel)** for real call recordings and upgrade the lexicon engine to **LLM semantic extraction + XGBoost calibration** trained on historical closed-won bookings."
