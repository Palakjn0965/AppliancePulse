## PROJECT CONTEXT

You are acting as my lead engineer for a hackathon project called **AppliancePulse** — a predictive maintenance platform for home appliances in India (RO purifiers, geysers, ACs).

**The problem:** Indian homes run appliances that degrade silently due to hard water, dust, and heavy usage. Today, failure is the first signal — by the time someone notices, they've either drunk high-TDS water for weeks, paid 2-3x for emergency repair, or had a health issue linked to the appliance without knowing it. Existing "smart home" products solve convenience (turn it on remotely), not foresight (tell me it's about to fail).

**The solution:** AppliancePulse ingests appliance usage data, enriches it with hyperlocal environmental data (water hardness/TDS by pincode, AQI/dust by locality), predicts component wear using an ML model, and uses a GenAI layer to turn raw predictions into plain-language, consequence-framed alerts (e.g. not "72% wear" but *"RO filter at 85% — replace in 2 weeks or TDS will likely cross the safe drinking limit"*).

**Hackathon scope (MVP):**
- One appliance type end-to-end: **RO purifier** (clearest health stakes, simplest data model), with geyser and AC stubbed/simplified as stretch goals.
- Simulated/manual usage data — no real IoT integration.
- Small seeded dataset for water hardness/AQI across 5-10 Indian cities — not a real nationwide dataset.
- Transparent formula-based / simple regression wear model — framed honestly as "rules-based v1, ML-ready architecture," not a black-box model.
- No payment or technician-booking integration.

**Data model:**
- `Appliance`: id, type (RO/Geyser/AC), install_date, location (pincode), model_lifespan_days
- `UsageLog`: appliance_id, date, usage_hours/cycles
- `EnvironmentData`: pincode, water_hardness_ppm, aqi
- `WearPrediction`: appliance_id, component, wear_pct, predicted_failure_date, last_updated
- `Alert`: appliance_id, urgency, message, generated_at, status (active/snoozed/resolved)

**Stack:** Monorepo with `/backend` (Python, FastAPI) and `/frontend` (React/Next.js). Groq API (Llama-3.3-70b) for the GenAI alert layer. sklearn Random Forest for the wear predictor. Recharts for visualizations on the frontend.

**Tone for the pitch:** *"Every smart home product today asks 'can I control this from my phone.' Nobody asks 'will this fail on me next week, and what will it cost my health or my wallet.' We used local water and air data — the two things every Indian home already silently fights — to predict wear before it becomes a crisis, and GenAI to make sure the alert is the kind of message that actually gets a person to act, not swipe away."*

---

## HOW I WANT YOU TO WORK

This build happens in **7 phases**, listed below in order. For each phase:

1. Read the phase's task list carefully before starting.
2. Execute the tasks in that phase only — do not jump ahead to later phases.
3. When you finish a phase, give me a short summary of what you built/changed, flag anything that deviated from the plan or any assumption you made, and explicitly **ask for my go-ahead before starting the next phase**.
4. Do not proceed to the next phase until I reply with an explicit approval (e.g. "go ahead," "approved," "next phase").
5. If a task in a phase is ambiguous, ask me a clarifying question rather than guessing silently — but don't block on minor implementation details you can reasonably decide yourself (e.g. exact variable names).

---

## PHASE 1 — Project Setup & Data Foundation (~30 min)

- Create a monorepo with `/backend` (Python FastAPI) and `/frontend` (React/Next.js). Init git, connect to GitHub.
- Generate a synthetic appliance usage dataset — RO cycles, geyser runtime hours, AC filter hours, water TDS, dust index, city — 500 rows as CSV.
- Generate a water hardness and dust index lookup table for 20 Indian cities (Delhi, Mumbai, Chennai, Bengaluru, etc.) as JSON.
- Scaffold the full backend folder structure: `/models`, `/data`, `/routes`, `api.py`, `predict.py`, `requirements.txt`.
- Set up `.env` with a Groq API key placeholder. Confirm the folder structure looks correct before moving forward.

**Stop and show me the repo structure + both generated datasets before Phase 2.**

---

## PHASE 2 — ML Model: Degradation Predictor (~60 min)

- Write `train_model.py` using sklearn Random Forest, with a preprocessing pipeline, train/test split, and `joblib` model save.
- Features: usage hours, water TDS, hardness level, dust index, city (encoded), appliance age in months, days since last serviced. Target: wear % (0-100).
- Write `predict.py` — loads `model.pkl` and returns wear %, days-to-failure estimate, and a confidence score given appliance inputs.
- Validate the feature engineering logic — check that TDS and hardness are weighted sensibly for RO vs geyser vs AC appliances.
- Run `python train_model.py` — verify `model.pkl` saves correctly and `predict.py` returns sensible wear percentages for test inputs.

**Stop and show me sample predict.py output for a couple of test cases before Phase 3.**

---

## PHASE 3 — GenAI Alert Layer (~45 min)

- Design a system prompt for Groq that takes ML prediction numbers and converts them into plain Hindi/English alerts with health consequences and cost implications.
- Write `alert_generator.py` — reads `predict.py` output, calls the Groq API (llama-3.3-70b), returns structured alert JSON with: appliance name, wear %, days to failure, urgency level, plain message, recommended action.
- Urgency levels: CRITICAL (80-100% wear), WARNING (60-80%), MONITOR (40-60%), OK (0-40%). Each maps to a different prompt tone — urgent vs advisory vs informational.
- Wire `predict.py` output directly into `alert_generator.py` — one function call should return the complete alert array ready for the API response.
- Test with: Delhi home + 3-year-old RO + high TDS. Verify the alert reads something like *"RO membrane at 87% — replace within 10 days or TDS exceeds 500 ppm BIS safe limit."*

**Stop and show me the generated alert for the Delhi test case before Phase 4.**

---

## PHASE 4 — FastAPI Backend: REST Endpoints (~45 min)

- Write `api.py` with four endpoints: `POST /predict`, `GET /cities`, `GET /appliances`, `GET /health`.
- `POST /predict` accepts city, appliances array (type, age_months, usage_hours, last_serviced_date). Returns: alerts array sorted by urgency, city water quality summary, total cost savings estimate.
- Write all Pydantic models for request/response types — `ApplianceInput`, `PredictionRequest`, `AlertResponse`, `CityInfo`.
- Add CORS middleware for all origins so the React frontend can call the API.
- Start the server with `python -m uvicorn api:app --port 8000` and test all endpoints via Swagger UI at `localhost:8000/docs`.

**Stop and confirm all four endpoints work correctly via Swagger before Phase 5.**

---

## PHASE 5 — Frontend Dashboard: React + Next.js (~60 min)

- Build the dashboard UI: city dropdown + appliance setup form, alert cards with urgency color borders, radial wear gauge per appliance, cost savings panel.
- Read all existing frontend files and fix any import errors or missing dependencies before touching anything.
- Write `lib/api.ts` — all `fetch()` calls to the FastAPI backend: `submitPrediction()`, `getCities()`, `getAppliances()` with TypeScript types matching the Pydantic models.
- Add a Recharts `RadialBarChart` per appliance — green 0-60%, amber 60-80%, red 80-100% wear zones. Animate fill on data arrival.
- Alert cards: colored left border (red=CRITICAL, amber=WARNING, green=OK), appliance icon, plain-language message, days-to-failure badge, "Schedule Service" button.
- Test the full flow: select Delhi, add RO + geyser + AC with real ages, submit — verify all three alerts appear with correct urgency levels.

**Stop and show me a screenshot/description of the working dashboard before Phase 6.**

---

## PHASE 6 — Cost & Health Impact Layer (~30 min)

- Write a cost lookup table: RO filter service ₹800 vs replacement ₹8,000; geyser element ₹600 vs full unit ₹4,500; AC filter cleaning ₹400 vs coil replacement ₹6,000.
- Write `cost_calculator.py` — takes wear % and appliance type, returns: service cost now, failure repair cost, money saved by acting now.
- Add a "₹ saved by acting now" card on the dashboard — large rupee number in green, with breakdown below.
- Add a city water quality badge on the dashboard — TDS level, hardness rating (SOFT/MODERATE/HARD/VERY HARD), dust index for the selected city.
- Generate a one-line health risk statement per appliance type (e.g. "RO above 500 ppm TDS causes kidney stress over 6 months") and include it in each alert card footer.

**Stop and confirm the cost and health layers are wired into the dashboard before Phase 7.**

---

## PHASE 7 — Demo Prep: Nail the Wow Moment (~30 min)

- Set a preset demo profile: Delhi home, 3-year-old RO with 1,400 usage hours, 5-year-old geyser, 2-year-old AC. Delhi's high TDS + high dust should produce the most dramatic alerts.
- Confirm the demo produces all three urgency levels at once — RO critical (red), geyser warning (amber), AC monitor (green) — for visual impact.
- Add a "Compare cities" toggle — same appliances, switch Delhi → Bengaluru, and watch the RO status drop from CRITICAL to WARNING, to prove local water context is the core insight.
- Write a 2-minute pitch script — open with "your RO might be silently poisoning your family and you'd never know," close with the total ₹ saved across all appliances.
- Run the full demo 3 times end-to-end — verify the pipeline is stable, alerts are consistent, and the cost savings number appears correctly every run.

**This is the final phase — after this, give me a full readiness summary: what works, any known bugs, and what to say if a judge asks about the "rules-based v1" model honesty point.**

---

## GROUND RULES THROUGHOUT

- Be upfront in the UI/pitch that: water hardness data is a small seeded demo dataset (not a real nationwide DB), and the wear model is a "rules-based v1, ML-ready architecture," not a validated production model. Don't let the demo overstate accuracy.
- Prioritize a working, stable end-to-end demo over polish — if you're short on time, cut scope (drop geyser/AC, drop Hindi toggle) rather than leave the RO flow broken.
- Ask before installing any new major dependency outside what's specified above.
