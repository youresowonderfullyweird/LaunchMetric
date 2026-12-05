# LaunchMetric 3.1 — local integrated MVP

Evidence-aware startup simulation, not a guarantee of real-world outcomes. This reconstructed project combines the earlier Step 5/6 archive with a new engine and frontend; it is not a merge of your local working tree.

## Run locally (two terminals)

Python 3.11–3.13 recommended; Node 20+.

```bash
cd backend
python -m venv .venv
source .venv/bin/activate.fish # fish; bash: source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
# Edit .env to insert your keys, then check:
python -m scripts.check_config # exits 1 if either key is missing
python -m pytest tests -v
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

```bash
cd frontend
npm install
npm run build
npm run dev
```

Open http://localhost:5173. API docs http://127.0.0.1:8000/docs. No key or database needed for simulation, evidence, demos or fallback advice. Optional GEMINI_API_KEY and TAVILY_API_KEY enable research-grounded estimates; no paid provider fallback.

## PostgreSQL (optional for project saving)

From root: `docker compose -f infra/docker-compose.yml up -d`. From backend with venv active: `python -m alembic upgrade head`, then `python -m scripts.seed`. Database credentials in .env.example are local development defaults only. Keep the service local; no authentication is implemented.

## Data and evidence

Select a demo or enter an idea, review numeric fields, attach source observations or import a monthly CSV. The included `examples/monthly_records.csv` is synthetic, not a real business dataset. CSV must have consecutive ordered months (YYYY-MM), customers, units, revenue, variable_cost, fixed_cost, marketing, new_customers, lost_customers. All numbers nonnegative, same currency. Revenue and variable cost are aggregate net amounts; do not mix units. Historical calibration uses training months for price, unit cost and expense averages; the last month supplies current customer count. The holdout is a naive revenue-mean baseline, not a validated full-engine backtest. Acquisition/demand remain estimates. Source observations are user-supplied, not fetched or independently authenticated. Use consistent units; confidence is heuristic. Live Tavily search is optional; retrieved snippets are not independently authenticated.

## Model

36 months, 500/1000 vectorized trajectories. Food uses orders/customer, SaaS subscriptions/customer, EV kWh/customer and monthly kWh capacity. Retail/service use the same generalized unit model. Demand limits acquisition; marketing and organic leads generate customers, churn reduces them; capacity caps units and records unmet units. Discount, commission, cost inflation, random price/demand/cost/conversion/churn and competitor pressure are modeled. Cash is cumulative operating profit plus injections less setup. Survival means cash never negative; break-even means first nonnegative monthly operating profit. No taxes, debt, inventory working capital, or calibrated joint distributions. Sensitivity uses same seed and ±20% absolute slider baselines; recommendations are separate simulations, not real-world validation. Demo outputs are computed from illustrative assumptions and may show extreme survival values.

## API

POST /api/analyze, /simulate, /risks, /sensitivity, /advise, /evidence, /dataset, /projects (all under /api); GET /api/projects, /api/projects/{id}, /api/demos/{kind}. Simulation endpoints take SimulationRequest. Project save recomputes 1000-run results and deterministic recommendations. Swagger has full request schemas.

## Verification and limits

21 backend tests passed in the build environment. Python syntax compilation passed. Frontend dependency installation blocked by missing npm cache; TypeScript syntax transpilation passed; frontend build/browser behavior not verified. PostgreSQL migrations, seed and live LLM not tested (no database/credentials/driver in build environment). Deployment deliberately excluded. No real market dataset supplied; demo results are illustrative. This is an MVP, not a production-ready financial research product.

## V3 questionnaire and research tracker
Set `GEMINI_API_KEY`, `GEMINI_MODEL` (configurable default `gemini-2.5-flash`) and `TAVILY_API_KEY` in backend/.env, then restart FastAPI. Check model availability and free-tier quota in your account. No paid provider fallback; provider quotas/billing are controlled by your accounts. Free-tier providers may process submitted business information; do not submit confidential data. The questionnaire sends name, idea, problem, business type, customers, location, investment, expected funding and optional monthly quantity to Gemini. Tavily receives business type, a truncated idea, location and currency. Product and E-commerce require monthly production/fulfilment capacity; other categories omit it. Expected funding is excluded from starting cash; an explicit what-if control assumes receipt upfront. No financing terms are modeled.

POST /api/analyze/stream emits newline-delimited JSON with actual stage updates, source snippets and final assumptions. The existing /api/analyze remains backward compatible. Research covers six numeric fields with two distinct hostnames, exact snippet quotes, literal numeric matches and a spread check. This is preliminary evidence, not independent verification. Competitors are hypothetical. Review assumptions before running simulations. Dashboard tabs separate overview, market and risk/strategy; click Calculate risks, sensitivity and verified advice to populate the last section. Beige/ivory theme replaces violet. Frontend syntax transpilation passed, but full build/browser and live Gemini/Tavily calls are unverified. PostgreSQL and deployment remain untested/deferred. No API keys included.

## Clean upgrade from older versions
Extract into a new directory; do not merge with older versions. The archive includes only `.env.example`, never a private `.env`. If an older `.env` contains legacy settings, back it up and copy the new example, then re-enter your keys. The configuration check only verifies presence, not validity or quota. Restart the backend after changing keys.

## LaunchMetric upgrade

LaunchMetric retains the existing Gemini/Tavily pipeline. The financial mascot is a CSS-animated, shaded 3D-style character (not a mesh renderer). Its state uses net operating profit less setup, selected scenario runway and overall Monte Carlo survival. Loss: negative net, cash exhaustion, or survival below 50%; strong potential: net above 10% of starting capital and survival at least 75% with no cash exhaustion; otherwise moderate. These are UI heuristics, not validated risk thresholds. Monthly averages and 36-month ROI are projections, not guaranteed returns.

Location comparison: add independent regional scenarios with explicit demand, price, supply cost and capital. Other assumptions/events are inherited, not independently researched. Pie area is absolute net result with loss colors; it is not consolidated profit share. Regional comparisons are temporary UI state and not included in saved projects or PDF. Historical annual series are not retained by the existing dataset importer, so the yearly chart is projected only.

Download PDF uses POST /api/report.pdf and ReportLab; it recomputes the request, includes three scenarios, yearly operating profit, cash graph, assumptions, risks, evidence and deterministic strategy experiments (not the current Gemini advice). No API key required for PDF. Run pip install -r requirements.txt again. The browser print stylesheet is also available via browser Print.

Tests: 22 backend tests passed in the build environment. The retry unit test now mocks live research. TypeScript syntax transpilation passed; full type checking, npm build and browser animation testing remain unverified because dependencies were unavailable offline. Live Gemini/Tavily and PostgreSQL remain unverified. Use a fresh directory and copy only your own API keys into backend/.env.

## V5 BI workspace
The Overview now includes a compact filterable BI workspace above the existing V4 mascot and charts. Period filters slice the BI charts only; legacy charts and mascot remain full 36-month forecasts. Industry is the current business profile (read-only). City filters apply to independently simulated locality alternatives. Add locality/product assumptions explicitly; no invented geographic or product allocations. Positive-profit donut excludes losses, which are listed separately. Risk funnel uses full-horizon realistic rule counts, not probabilities. Currency selection defines the input currency, not FX conversion. Research progress counts resolved stages including skipped ones; review and simulation remain separate steps. PDF remains the existing full-horizon report, not a filtered BI export.

## V6 focused dashboard
Overview has four primary charts and a compact mascot, KPI strip, and what-if controls. Advanced Analytics retains regional/product comparisons and financial detail; Market and Risk & strategy are separate tabs. Monthly chart horizon changes only monthly charts; KPI, mascot, annual chart and PDF remain full 36-month projections. Slider edits use the existing simulation API (500-run debounced preview, 1000-run final); fixed operating cost changes adjust rent, salaries, utilities and other fixed costs proportionally from the dashboard-entry baseline. Funding is an explicit upfront capital scenario, not secured money. Reset restores the dashboard-entry request. Original comparison is session-local to the mounted dashboard. Live API and browser testing remain required.

## V6.1 update
The animated mascot is removed. Overview now displays a location-profit donut (positive results only, losses listed separately), premium KPI cards, revised chart colours and simulation-grounded insights. Regional comparisons require user-entered assumptions and are independent scenarios. AI strategy experiments are generated on demand.

## V6.2
Advanced Analytics replaced with a dedicated Risk tab. Risk severity is rule-based; cash exhaustion is conditional Monte Carlo frequency. Backend adds loss, margin, no-revenue and capacity signals.

## V7 commercial validation
Fresh analyses use a separate Gemini six-dimension critique. Missing assessment is explicitly unknown. New launch estimates assume zero confirmed paying customers, at most 20 organic leads/month, 5% conversion (1% if any dimension is weak), and at most 2% monthly demand growth. These are editable conservative planning priors, not measured benchmarks. Monte Carlo adds persistent conversion and cost uncertainty for assessed ideas. Cash survival remains a conditional simulation frequency, not probability of commercial success. Existing demos and saved assumptions require fresh analysis for the new critique. No live API or empirical calibration was performed in packaging.

## V7.1 questionnaire
Scoped emerald/ivory questionnaire styling and local SVG question icons. No backend or dashboard changes. TypeScript syntax checked; full build/browser not verified.

### V8 enterprise interface
Full-width responsive application shell, collapsible desktop sidebar and mobile drawer, shared navy/ivory/gold design tokens, two-column questionnaire on wide screens, review workspace, interactive scenario cards, and saved-project grid. Existing backend and API contracts are unchanged. Profile is a local workspace indicator, not authentication. Backend tests: 25 passed; frontend TSX syntax checks passed. Full frontend build blocked by missing npm dependencies in the packaging environment; browser layout not verified.

### V8.2
Questionnaire-only warm ivory/champagne hero and full-width vertical form, including capital fields. Retains black SVG icons. Backend and other pages unchanged.

## V8.3
Black and champagne frontend palette, monochrome icons; vertical questionnaire retained. Backend unchanged.

## V8.4
Light champagne, gold and white workspace; original V6.1 KPI gradients restored. Black text/icons and semantic risk colours retained. Vertical questionnaire and backend unchanged.

### V8.5
Centered evaluation page with local robot SVG, real backend stage checklist and progress; no simulation logic changes.

### V9 mascot
Overview displays a modular animated SVG companion based on the completed selected scenario, net after setup, cash runway, survival and commercial assessment. Loss always takes precedence; weak commercial assessment or survival below 75% blocks celebration. Near break-even means nonnegative net within 0.5% of revenue (minimum one currency unit). Missing or uncertain commercial assessment prevents celebration. These are UI heuristics, not new financial calculations. Reduced-motion preferences are respected. No new dependencies.

## V9.1 cinematic mascot
Actual scenario net result drives the synchronized coin lift or collision sequence. Magnitude uses a bounded logarithmic visual scale. Existing risk gating and replay remain. CSS/SVG only; reduced motion supported.

## V11 Premium UI
Adds a final visual stylesheet for navigation, questionnaire, evaluation, review, dashboard, risk, saved projects and responsive layouts. Retains V10.1 charts, mascot and backend. No new dependencies. Full browser/build/accessibility validation is pending; V10 security limitations still apply.

## V12 — Parallel Universe Simulator
Open Parallel Universe from the sidebar after analyzing an idea or loading a demo. Three isolated copies of the current request start with the same assumptions; edit channel-specific inputs before comparing. Each runs the existing `/api/simulate` endpoint with 1,000 Monte Carlo trials and the same seed. Existing scheduled events are inherited. Commercial assessments are cleared for the alternatives; edited evidence is removed. Results are session-local and reset on leaving the page. No automatic market research or recommendation is implied. Existing backend and mascot are unchanged. TypeScript syntax checked; full frontend build and browser tests remain pending.

### V17.1
Saved projects support authenticated owner-scoped DELETE with confirmation. Research errors now expose a reference ID and backend logs include traceback diagnostics. Firebase initialization errors return a controlled response. The reported local HTTP 500 was not reproduced; check backend logs after retrying. No credentials are included. Run `python -m pytest tests/test_project_delete.py -q` in the configured backend environment.


## PS-FIN-02 requirement traceability

| Requirement / capability | Implementation |
|---|---|
| Startup intake and validation | `frontend/src/App.tsx`, `frontend/src/api/research.ts`, `backend/app/schemas/api.py` |
| AI-assisted startup analysis | `backend/app/ai/analyze.py`, `backend/app/ai/provider.py`, `backend/app/ai/prompts.py` |
| Deterministic financial simulation | `backend/app/engine/simulate.py`, `backend/app/engine/sensitivity.py` |
| Risk and bottleneck analysis | `backend/app/engine/risks.py`, `backend/app/engine/bottlenecks.py` |
| Market evidence and dataset calibration | `backend/app/research/live.py`, `backend/app/research/evidence.py` |
| Financial dashboard and scenario views | `frontend/src/FinancialDashboard.tsx`, `frontend/src/RiskPanel.tsx`, `frontend/src/ParallelUniverse.tsx`, `frontend/src/BI.tsx` |
| Persistence and owner-scoped projects | `backend/app/api/router.py`, `backend/app/firebase_auth.py`, `firestore.rules` |
| PDF reporting | `backend/app/api/report.py` |
| Security controls | `backend/app/security.py`, `backend/app/firebase_auth.py`, `backend/app/main.py` |
| Accessibility and keyboard support | `frontend/src/accessibility.tsx`, `frontend/src/style.css`, `frontend/e2e/accessibility.spec.ts` |

### Architecture

```text
Browser (React + TypeScript)
  | Firebase ID token / JSON API
  v
FastAPI API + security middleware
  |-- AI provider (structured, schema-validated outputs)
  |-- Deterministic financial simulation / risk engine
  |-- Evidence retrieval and calibration
  |-- Firebase owner-scoped project storage
  `-- PDF report generation
       |
       v
PostgreSQL (relational application data)
```

### Deterministic vs. AI methodology

Financial projections, Monte Carlo paths, sensitivity analysis, risk rules, and scenario comparisons are computed by deterministic Python code from the submitted assumptions and seed. AI is used for qualitative analysis, structured advice, and extracting candidate observations from retrieved snippets. AI output is validated against Pydantic schemas; retrieved snippets remain untrusted and must be independently checked. AI does not replace or directly alter the simulation engine's calculations.

### Local run

Backend (from the repository root):

```bash
cd backend && python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt && uvicorn app.main:app --reload
```

Frontend (second terminal):

```bash
cd frontend && npm ci && npm run dev
```

Set Firebase and optional AI/research credentials in `backend/.env` and the frontend Firebase configuration in `frontend/.env.local`. Never commit real credentials.

### Docker run

From the repository root: `docker compose -f infra/docker-compose.yml up --build`. Configure Firebase credentials and production CORS origins through deployment secrets/environment before exposing the service publicly.
