# Patient Health Risk Prediction Agent

An AI agent that predicts a patient's risk of **Type 2 Diabetes**, **Heart Disease**,
**Chronic Kidney Disease**, and **Stroke** from structured health-record data, and
generates **personalized, explainable recommendations** for each condition.

Built to be embedded directly in Python, served as an HTTP API, or connected to an
external platform such as **CloudCare**.

> ⚠️ **This is a decision-support tool, not a diagnostic device.** Every response
> includes a disclaimer and is meant to support — not replace — a qualified
> clinician's judgment. See [Important limitations](#important-limitations).

---

## Architecture

```
health_risk_agent/
├── data/
│   └── generate_data.py       # Synthetic patient dataset generator
├── models/
│   ├── train_models.py        # Trains + calibrates one classifier per disease
│   └── artifacts/              # Saved models + schema (created after training)
├── app/
│   ├── agent.py                # PatientHealthRiskAgent — the core agent class
│   ├── recommendations.py      # Rule-based personalized recommendation engine
│   └── api.py                  # FastAPI service (this is what CloudCare talks to)
├── demo.py                     # CLI demo across 3 example patients
└── requirements.txt
```

**How a prediction flows:**

1. A patient record (20 clinical fields — age, BMI, BP, lipids, glucose, HbA1c,
   kidney markers, lifestyle factors, family history) comes in.
2. `PatientHealthRiskAgent` validates the record, fills safe defaults for optional
   fields, and runs it through **four independently trained, calibrated models**
   (one per disease).
3. Each model returns a **calibrated probability** (not just a class), which is
   bucketed into Low / Moderate / High risk tiers.
4. The agent extracts the **top 3 contributing factors** per disease (via
   standardized coefficient/importance × value), so every risk score comes with
   a plain-language "why."
5. `recommendations.py` turns out-of-range values and risk tiers into concrete,
   prioritized, personalized guidance — plus general lifestyle recommendations
   that apply across conditions.

## Why calibration matters (a design choice worth knowing about)

The models are wrapped in `CalibratedClassifierCV` (isotonic calibration) rather
than trained with `class_weight="balanced"`. Balanced class weights improve
precision/recall at a fixed threshold but **distort the actual probability
value** — and since this agent shows the raw probability to users as a "risk %,"
getting that number honest mattered more than optimizing a classification
threshold. AUCs are 0.83–0.88 across all four conditions on held-out data.

## Setup & Running the AI Agent

```bash
pip install -r requirements.txt

# 1. Train models (already pre-trained and saved in models/artifacts)
python models/train_models.py

# 2. Run the AI Agent Demonstration (CLI with What-If Simulation)
python demo.py

# 3. Run Interactively in Terminal
python demo.py --interactive

# 4. Launch the Interactive Web Dashboard & REST API
python demo.py --web
# Visit http://localhost:8000 for the visual web interface, or /docs for OpenAPI specs

# 5. Or launch the Streamlit Interface
streamlit run app_ui.py
```

### Using the agent directly in Python

```python
from app.agent import PatientHealthRiskAgent

agent = PatientHealthRiskAgent()
report = agent.predict({
    "age": 58, "sex": 1, "bmi": 31.2, "systolic_bp": 148, "diastolic_bp": 92,
    "total_cholesterol": 240, "hdl_cholesterol": 38, "ldl_cholesterol": 165,
    "triglycerides": 210, "fasting_glucose": 132, "hba1c": 6.8,
    "creatinine": 1.4, "egfr": 68, "waist_circumference": 106,
    "smoker": 1, "alcohol_use": 1, "physical_activity_score": 1,
    "family_history_diabetes": 1, "family_history_heart": 1,
    "family_history_kidney": 0, "family_history_stroke": 1,
})
print(report["highest_risk_condition"], report["overall_flag"])
```

Only these fields are strictly required (no safe default exists):
`age, sex, bmi, systolic_bp, diastolic_bp, total_cholesterol, hdl_cholesterol,
ldl_cholesterol, fasting_glucose, waist_circumference`. Everything else
(triglycerides, hba1c, creatinine, egfr, smoker, alcohol_use, activity level,
family history) falls back to a population-average default if omitted, so
partial CloudCare records still produce a result.

---

## Connecting to CloudCare

The `app/api.py` FastAPI service is the integration surface. Point CloudCare's
backend at it like any other internal microservice:

| Endpoint | Method | Purpose |
|---|---|---|
| `/predict` | POST | Single patient → full risk report |
| `/predict/batch` | POST | List of patients → list of reports |
| `/health` | GET | Liveness/readiness check |
| `/docs` | GET | Interactive OpenAPI/Swagger docs (auto-generated) |

**Recommended integration pattern:**

1. **Deploy this service** behind CloudCare's internal network (Docker container,
   or any host that can run `uvicorn`). Give it a stable internal URL, e.g.
   `http://risk-agent.internal:8000`.
2. **CloudCare calls `POST /predict`** whenever a patient record is created or
   updated, passing your own `patient_id` through (it's echoed back unchanged
   in the response) so you can join the result to your patient table.
3. **Store the returned JSON** (probabilities, tiers, top factors,
   recommendations) alongside the patient record, or display it directly in
   CloudCare's UI — the response is already structured per-disease for
   straightforward rendering (e.g. one card per condition).
4. **Batch mode** (`/predict/batch`) is available for nightly re-scoring of an
   entire patient panel rather than one-by-one calls.
5. **Auth**: this service has no built-in auth (it assumes it sits behind
   CloudCare's own network/API gateway). Add an API-key or JWT check in
   `app/api.py` (a FastAPI `Depends()` on a header check) before exposing it
   beyond a trusted internal network.
6. **Swap in real data**: `models/train_models.py` currently trains on
   synthetic data (`data/generate_data.py`). Once CloudCare has enough
   de-identified, consented historical outcomes data, point `train_all()` at
   a real CSV with the same column schema (see `models/artifacts/schema.json`
   after first training) and retrain — nothing else in the pipeline changes.

Example CloudCare-side call:

```python
import requests

resp = requests.post("http://risk-agent.internal:8000/predict", json={
    "patient_id": patient.cloudcare_id,
    "age": patient.age, "sex": patient.sex_code, "bmi": patient.bmi,
    "systolic_bp": patient.latest_vitals.sbp, "diastolic_bp": patient.latest_vitals.dbp,
    "total_cholesterol": patient.labs.total_chol, "hdl_cholesterol": patient.labs.hdl,
    "ldl_cholesterol": patient.labs.ldl, "fasting_glucose": patient.labs.glucose,
    "waist_circumference": patient.waist_cm,
})
risk_report = resp.json()
```

---

## Important limitations

- **Training data is synthetic**, generated from established epidemiological
  risk-factor relationships (age, BMI, blood pressure, lipids, glucose, kidney
  markers, smoking, family history) with realistic noise — not real patient
  records. Retrain on real, de-identified, consented outcomes data before any
  clinical use.
- **This tool does not diagnose.** It produces a statistical risk estimate.
  Every API response includes a `disclaimer` field for this reason — don't
  strip it out in the CloudCare UI.
- **Regulatory considerations**: depending on jurisdiction and how CloudCare
  presents this to clinicians/patients, a tool like this may be considered
  Software as a Medical Device (SaMD) and subject to regulatory review (e.g.
  FDA in the US) before clinical deployment. This project is a starting
  engineering scaffold, not a cleared medical product.
- **Fairness/bias**: before using with a real population, evaluate model
  performance across demographic subgroups (age, sex, ethnicity if available)
  — synthetic data here does not capture real-world health disparities.
