"""
Patient Health Risk Prediction Agent — Interactive CLI Demonstration.

Usage:
  python demo.py                 # Run automated evaluation across clinical profiles & what-if demo
  python demo.py --interactive   # Interactively input or choose patient records in terminal
  python demo.py --web           # Launch interactive web dashboard & REST API on http://localhost:8000
"""

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from app.agent import PatientHealthRiskAgent

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

PATIENTS = {
    "Low-Risk (Healthy Adult)": {
        "age": 32, "sex": 0, "bmi": 22.4, "systolic_bp": 112, "diastolic_bp": 74,
        "total_cholesterol": 170, "hdl_cholesterol": 65, "ldl_cholesterol": 90,
        "triglycerides": 85, "fasting_glucose": 82, "hba1c": 5.0,
        "creatinine": 0.8, "egfr": 105, "waist_circumference": 72,
        "smoker": 0, "alcohol_use": 0, "physical_activity_score": 3,
        "family_history_diabetes": 0, "family_history_heart": 0,
        "family_history_kidney": 0, "family_history_stroke": 0,
    },
    "Moderate-Risk (Borderline Metabolic)": {
        "age": 49, "sex": 1, "bmi": 27.8, "systolic_bp": 132, "diastolic_bp": 84,
        "total_cholesterol": 205, "hdl_cholesterol": 46, "ldl_cholesterol": 130,
        "triglycerides": 160, "fasting_glucose": 108, "hba1c": 5.9,
        "creatinine": 1.0, "egfr": 88, "waist_circumference": 96,
        "smoker": 0, "alcohol_use": 1, "physical_activity_score": 1,
        "family_history_diabetes": 1, "family_history_heart": 0,
        "family_history_kidney": 0, "family_history_stroke": 0,
    },
    "High-Risk (Multiple Comorbidities)": {
        "age": 63, "sex": 1, "bmi": 33.5, "systolic_bp": 156, "diastolic_bp": 96,
        "total_cholesterol": 255, "hdl_cholesterol": 34, "ldl_cholesterol": 175,
        "triglycerides": 240, "fasting_glucose": 145, "hba1c": 7.4,
        "creatinine": 1.6, "egfr": 55, "waist_circumference": 112,
        "smoker": 1, "alcohol_use": 1, "physical_activity_score": 0,
        "family_history_diabetes": 1, "family_history_heart": 1,
        "family_history_kidney": 1, "family_history_stroke": 1,
    },
}


def print_banner():
    print("=" * 78)
    print("       PATIENT HEALTH RISK AI AGENT - CLINICAL DECISION SUPPORT")
    print("=" * 78)
    print(" Multi-disease calibrated risk prediction (Diabetes, Heart, Kidney, Stroke)")
    print(" Explainable AI (XAI) feature attribution & Counterfactual 'What-If' simulator")
    print("-" * 78)


def display_patient_report(label: str, report: dict):
    print("\n" + "#" * 78)
    print(f" PROFILE: {label.upper()}")
    print("#" * 78)

    composite = report["composite_score"]
    v_age = composite["estimated_vascular_age"]
    c_age = composite["chronological_age"]
    v_delta = composite["vascular_age_delta"]
    sign = "+" if v_delta > 0 else ""

    print(f" OVERALL RISK TIER       : [{report['overall_flag'].upper()}]")
    print(f" PRIMARY HEALTH THREAT   : {report['highest_risk_condition']}")
    print(f" CARDIOMETABOLIC BURDEN  : {composite['cardiometabolic_burden_score']} / 100 ({composite['burden_tier']})")
    print(f" CHRONOLOGICAL AGE       : {c_age:.0f} years")
    print(f" ESTIMATED VASCULAR AGE  : {v_age:.1f} years ({sign}{v_delta:.1f} years)")
    print("-" * 78)

    print(f" {'DISEASE':<26} {'PROBABILITY':<14} {'TIER':<10} {'TOP CONTRIBUTING FACTOR'}")
    print("-" * 78)
    for target, res in report["risks"].items():
        top_factor_str = "None"
        if res.get("top_factors"):
            tf = res["top_factors"][0]
            dir_sym = "(+)" if tf["effect"] == "increases" else "(-)"
            unit_str = f" {tf['unit']}" if tf['unit'] else ""
            top_factor_str = f"{dir_sym} {tf['label']}: {tf['value']}{unit_str}"

        print(f" {res['disease']:<26} {res['risk_percent']:>5.1f}%        [{res['level']:<8}] {top_factor_str}")

    print("-" * 78)
    print(f" CLINICAL BRIEFING:")
    print(f"   {report['clinical_summary']}")

    action_plan = report.get("action_plan", {})
    if action_plan.get("urgent_actions"):
        print("\n URGENT CLINICAL ACTIONS:")
        for action in action_plan["urgent_actions"][:2]:
            print(f"   [!] ({action['category']}) {action['message']}")
            if action.get("target_goal"):
                print(f"       Target: {action['target_goal']}")
    elif report.get("general_recommendations"):
        print("\n TOP GENERAL RECOMMENDATION:")
        print(f"   -> {report['general_recommendations'][0]['message']}")


def display_what_if_demo(agent: PatientHealthRiskAgent):
    print("\n" + "=" * 78)
    print(" COUNTERFACTUAL 'WHAT-IF' INTERVENTION SIMULATION")
    print("=" * 78)
    print(" Scenario: The High-Risk patient undertakes intensive lifestyle & medical changes:")
    print("   1. Smoking Cessation (smoker: 1 -> 0)")
    print("   2. Blood Pressure Control (systolic BP: 156 -> 122 mmHg, diastolic BP: 96 -> 78 mmHg)")
    print("   3. Weight Loss & Glycemic Improvement (BMI: 33.5 -> 26.0, fasting glucose: 145 -> 105)")
    print("   4. Increased Physical Activity (score: 0 -> 2)")

    high_risk_patient = PATIENTS["High-Risk (Multiple Comorbidities)"]
    interventions = {
        "smoker": 0,
        "systolic_bp": 122,
        "diastolic_bp": 78,
        "bmi": 26.0,
        "fasting_glucose": 105,
        "physical_activity_score": 2,
    }

    sim = agent.simulate_interventions(high_risk_patient, interventions)

    print("-" * 78)
    print(f" SIMULATION IMPACT RESULT:")
    print(f"   {sim['summary']}")
    print("-" * 78)
    print(f" {'DISEASE':<26} {'BEFORE':<10} {'AFTER':<10} {'CHANGE':<12} {'TIER SHIFT'}")
    print("-" * 78)
    for target, comp in sim["disease_comparisons"].items():
        delta_str = f"{comp['absolute_risk_delta']:+.1f}%"
        shift_str = f"{comp['baseline_level']} -> {comp['projected_level']}"
        print(
            f" {comp['disease']:<26} "
            f"{comp['baseline_risk_percent']:>5.1f}%     "
            f"{comp['projected_risk_percent']:>5.1f}%     "
            f"{delta_str:<12} "
            f"{shift_str}"
        )
    print("=" * 78)


def interactive_mode(agent: PatientHealthRiskAgent):
    print("\n" + "=" * 78)
    print(" INTERACTIVE PATIENT ASSESSMENT MODE")
    print("=" * 78)
    print(" Select a preset profile or enter custom values:")
    presets = list(PATIENTS.keys())
    for i, name in enumerate(presets, 1):
        print(f"  {i}. {name}")
    print(f"  {len(presets) + 1}. Custom Patient Input")

    choice = input("\nEnter selection (1-4, default=2): ").strip()
    if not choice:
        choice = "2"

    if choice in ["1", "2", "3"]:
        selected_name = presets[int(choice) - 1]
        patient_data = PATIENTS[selected_name]
        rep = agent.predict(patient_data)
        display_patient_report(selected_name, rep)
    else:
        print("\nEnter patient metrics (press Enter for default):")
        try:
            age = float(input("Age [55]: ").strip() or 55)
            sex = int(input("Sex (0=Female, 1=Male) [1]: ").strip() or 1)
            bmi = float(input("BMI [28.5]: ").strip() or 28.5)
            sbp = float(input("Systolic BP [138]: ").strip() or 138)
            dbp = float(input("Diastolic BP [86]: ").strip() or 86)
            glucose = float(input("Fasting Glucose (mg/dL) [112]: ").strip() or 112)
            chol = float(input("Total Cholesterol (mg/dL) [215]: ").strip() or 215)
            hdl = float(input("HDL Cholesterol (mg/dL) [44]: ").strip() or 44)
            ldl = float(input("LDL Cholesterol (mg/dL) [140]: ").strip() or 140)
            smoker = int(input("Smoker (0=No, 1=Yes) [0]: ").strip() or 0)
            waist = float(input("Waist Circumference (cm) [94]: ").strip() or 94)

            custom_data = {
                "age": age, "sex": sex, "bmi": bmi, "systolic_bp": sbp, "diastolic_bp": dbp,
                "fasting_glucose": glucose, "total_cholesterol": chol, "hdl_cholesterol": hdl,
                "ldl_cholesterol": ldl, "smoker": smoker, "waist_circumference": waist,
            }
            rep = agent.predict(custom_data)
            display_patient_report("Custom Evaluated Patient", rep)
        except Exception as e:
            print(f"Error reading input: {e}")


def main():
    parser = argparse.ArgumentParser(description="Patient Health Risk Prediction AI Agent")
    parser.add_argument("--interactive", action="store_true", help="Launch interactive CLI prompt")
    parser.add_argument("--web", action="store_true", help="Launch FastAPI web dashboard and REST API")
    parser.add_argument("--port", type=int, default=8000, help="Web server port (default: 8000)")
    args = parser.parse_args()

    if args.web:
        import uvicorn
        from app.api import app
        print_banner()
        print(f" Launching Web Dashboard & REST API on http://127.0.0.1:{args.port} ...")
        print(" Press Ctrl+C to stop.")
        uvicorn.run(app, host="127.0.0.1", port=args.port)
        return

    agent = PatientHealthRiskAgent()
    print_banner()

    if args.interactive:
        interactive_mode(agent)
    else:
        for label, patient in PATIENTS.items():
            report = agent.predict(patient)
            display_patient_report(label, report)

        display_what_if_demo(agent)
        print("\n [Tip] Run with --interactive for custom inputs, or --web to open the browser dashboard.")


if __name__ == "__main__":
    main()
