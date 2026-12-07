"""
Streamlit Web Application for Patient Health Risk Prediction Agent.

Run:
  streamlit run app_ui.py
"""

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import streamlit as st
import pandas as pd
from app.agent import PatientHealthRiskAgent
from app.api import PRESETS

st.set_page_config(
    page_title="Patient Health Risk AI Agent",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

@st.cache_resource
def get_agent():
    return PatientHealthRiskAgent()

agent = get_agent()

# Custom CSS
st.markdown("""
<style>
    .main-header { font-size: 2.2rem; font-weight: 800; color: #0f766e; }
    .sub-header { color: #475569; font-size: 1rem; margin-bottom: 2rem; }
    .metric-card { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 1.2rem; margin-bottom: 1rem; }
    .badge-high { background-color: #fee2e2; color: #991b1b; padding: 4px 8px; border-radius: 6px; font-weight: bold; }
    .badge-moderate { background-color: #fef3c7; color: #92400e; padding: 4px 8px; border-radius: 6px; font-weight: bold; }
    .badge-low { background-color: #dcfce7; color: #166534; padding: 4px 8px; border-radius: 6px; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-header">🩺 Patient Health Risk AI Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Multi-Disease Clinical Decision Support & Counterfactual Intervention Engine</div>', unsafe_allow_html=True)

# Sidebar: Preset loader and inputs
st.sidebar.header("Patient Record Inputs")

preset_options = {"-- Custom / Manual --": None}
for k, v in PRESETS.items():
    preset_options[v["name"]] = k

selected_preset = st.sidebar.selectbox("Load Clinical Preset", list(preset_options.keys()), index=3)

# Load defaults based on preset
if preset_options[selected_preset]:
    p_data = PRESETS[preset_options[selected_preset]]["data"]
else:
    p_data = PRESETS["high_risk_comorbid"]["data"]

# Input controls in sidebar
with st.sidebar.expander("Demographics & Vitals", expanded=True):
    age = st.number_input("Age (years)", 18, 100, int(p_data["age"]))
    sex = st.selectbox("Biological Sex", ["Female (0)", "Male (1)"], index=int(p_data["sex"]))
    sex_val = 1 if "Male" in sex else 0
    bmi = st.number_input("BMI (kg/m²)", 12.0, 60.0, float(p_data["bmi"]), step=0.1)
    waist = st.number_input("Waist Circumference (cm)", 50.0, 180.0, float(p_data["waist_circumference"]), step=0.5)
    sbp = st.number_input("Systolic BP (mmHg)", 80, 240, int(p_data["systolic_bp"]))
    dbp = st.number_input("Diastolic BP (mmHg)", 50, 140, int(p_data["diastolic_bp"]))

with st.sidebar.expander("Blood Chemistry & Labs", expanded=True):
    glucose = st.number_input("Fasting Glucose (mg/dL)", 50, 400, int(p_data["fasting_glucose"]))
    hba1c = st.number_input("HbA1c (%)", 4.0, 16.0, float(p_data.get("hba1c", 5.4)), step=0.1)
    tot_chol = st.number_input("Total Cholesterol (mg/dL)", 100, 450, int(p_data["total_cholesterol"]))
    hdl = st.number_input("HDL Cholesterol (mg/dL)", 15, 120, int(p_data["hdl_cholesterol"]))
    ldl = st.number_input("LDL Cholesterol (mg/dL)", 30, 300, int(p_data["ldl_cholesterol"]))
    trig = st.number_input("Triglycerides (mg/dL)", 40, 800, int(p_data.get("triglycerides", 150)))
    creatinine = st.number_input("Serum Creatinine (mg/dL)", 0.3, 8.0, float(p_data.get("creatinine", 1.0)), step=0.1)
    egfr = st.number_input("eGFR (mL/min/1.73m²)", 10.0, 140.0, float(p_data.get("egfr", 90.0)), step=1.0)

with st.sidebar.expander("Lifestyle & Family History", expanded=False):
    smoker = st.selectbox("Smoking Status", ["Non-Smoker (0)", "Active Smoker (1)"], index=int(p_data.get("smoker", 0)))
    smoker_val = 1 if "Active" in smoker else 0
    alcohol = st.selectbox("Alcohol Intake", ["None / Low (0)", "Regular (1)"], index=int(p_data.get("alcohol_use", 0)))
    alcohol_val = 1 if "Regular" in alcohol else 0
    activity = st.select_slider("Physical Activity", options=[0, 1, 2, 3], value=int(p_data.get("physical_activity_score", 2)),
                                format_func=lambda x: {0: "Sedentary", 1: "Light", 2: "Moderate", 3: "Active"}[x])

    fam_dia = st.checkbox("Family History: Diabetes", value=bool(p_data.get("family_history_diabetes", 0)))
    fam_hrt = st.checkbox("Family History: Heart Disease", value=bool(p_data.get("family_history_heart", 0)))
    fam_kid = st.checkbox("Family History: Kidney Disease", value=bool(p_data.get("family_history_kidney", 0)))
    fam_str = st.checkbox("Family History: Stroke", value=bool(p_data.get("family_history_stroke", 0)))

# Prepare Patient Record
patient_record = {
    "age": age, "sex": sex_val, "bmi": bmi, "waist_circumference": waist,
    "systolic_bp": sbp, "diastolic_bp": dbp, "fasting_glucose": glucose, "hba1c": hba1c,
    "total_cholesterol": tot_chol, "hdl_cholesterol": hdl, "ldl_cholesterol": ldl, "triglycerides": trig,
    "creatinine": creatinine, "egfr": egfr, "smoker": smoker_val, "alcohol_use": alcohol_val,
    "physical_activity_score": activity, "family_history_diabetes": int(fam_dia),
    "family_history_heart": int(fam_hrt), "family_history_kidney": int(fam_kid),
    "family_history_stroke": int(fam_str),
}

# Run Agent
report = agent.predict(patient_record)

# Top Banner: Summary & Metrics
composite = report["composite_score"]
v_age = composite["estimated_vascular_age"]
c_age = composite["chronological_age"]
v_delta = composite["vascular_age_delta"]

col1, col2, col3, col4 = st.columns(4)
with col1:
    flag = report["overall_flag"]
    color = "#ef4444" if flag == "High" else ("#f59e0b" if flag == "Moderate" else "#10b981")
    st.metric("Overall Risk Tier", f"{flag.upper()}", help="Based on highest risk disease threshold")
with col2:
    st.metric("Primary Threat", report["highest_risk_condition"])
with col3:
    st.metric("Cardiometabolic Burden", f"{composite['cardiometabolic_burden_score']}/100", f"{composite['burden_tier']}")
with col4:
    st.metric("Estimated Vascular Age", f"{v_age:.1f} yrs", f"{v_delta:+.1f} yrs vs chron.")

st.info(f"📋 **Clinical Briefing**: {report['clinical_summary']}")

# Middle Tabs: Condition Cards & What-If Simulator
tab1, tab2, tab3 = st.tabs(["📊 Condition Breakdown & Explainability", "✨ What-If Intervention Simulator", "📝 Clinical Action Plan"])

with tab1:
    st.subheader("Disease Risk Probabilities & Contributing Factors")
    cols = st.columns(2)
    for idx, (target, res) in enumerate(report["risks"].items()):
        with cols[idx % 2]:
            tier_class = f"badge-{res['level'].lower()}"
            st.markdown(f"""
            <div class="metric-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <h4 style="margin:0;">{res['disease']}</h4>
                    <span class="{tier_class}">{res['level']}</span>
                </div>
                <h2 style="margin:0.5rem 0 0 0; color:#0f172a;">{res['risk_percent']}%</h2>
                <div style="font-size:0.8rem; color:#64748b; margin-bottom:0.8rem;">Calibrated risk probability</div>
            """, unsafe_allow_html=True)
            
            # Progress bar
            st.progress(min(1.0, max(0.01, res['probability'])))

            # Top Factors
            st.markdown("<b>Top Factors:</b>", unsafe_allow_html=True)
            for tf in res.get("top_factors", []):
                sym = "📈" if tf["effect"] == "increases" else "🛡️"
                color_txt = "#b91c1c" if tf["effect"] == "increases" else "#15803d"
                st.markdown(
                    f"<div style='font-size:0.82rem; color:{color_txt}; margin-bottom:2px;'>"
                    f"{sym} <b>{tf['label']}</b>: {tf['value']} {tf['unit']} "
                    f"({tf['relative_impact_percent']}% impact)</div>",
                    unsafe_allow_html=True
                )
            st.markdown("</div>", unsafe_allow_html=True)

with tab2:
    st.subheader("Simulate Target Health Interventions")
    st.write("Adjust hypothetical lifestyle and clinical targets below to measure their immediate projected impact:")

    sim_c1, sim_c2, sim_c3, sim_c4 = st.columns(4)
    with sim_c1:
        target_smoker = st.selectbox("Smoking Intervention", ["Stop Smoking (0)", "Active Smoking (1)"], index=0)
        target_smoker_val = 0 if "Stop" in target_smoker else 1
    with sim_c2:
        target_sbp = st.slider("Target Systolic BP (mmHg)", 100, 180, 122)
    with sim_c3:
        target_bmi = st.slider("Target BMI", 18.5, 40.0, 25.0, step=0.5)
    with sim_c4:
        target_activity = st.selectbox("Target Activity", ["Moderate (2)", "Active (3)", "Light (1)"], index=0)
        target_act_val = int(target_activity.split("(")[1][0])

    sim_changes = {
        "smoker": target_smoker_val,
        "systolic_bp": target_sbp,
        "diastolic_bp": min(80, int(target_sbp * 0.65)),
        "bmi": target_bmi,
        "physical_activity_score": target_act_val,
    }

    sim = agent.simulate_interventions(patient_record, sim_changes)

    st.success(f"🎉 **Projection**: {sim['summary']}")

    sim_df = []
    for t, comp in sim["disease_comparisons"].items():
        sim_df.append({
            "Disease": comp["disease"],
            "Baseline Risk": f"{comp['baseline_risk_percent']}% ({comp['baseline_level']})",
            "Projected Risk": f"{comp['projected_risk_percent']}% ({comp['projected_level']})",
            "Absolute Reduction": f"{comp['absolute_risk_delta']:+.1f}%",
            "Relative Reduction": f"{comp['relative_risk_change_percent']:+.1f}%",
        })
    st.table(pd.DataFrame(sim_df))

with tab3:
    st.subheader("Personalized Action Plan (ADA, ACC/AHA, KDIGO Guidelines)")
    plan = report.get("action_plan", {})
    
    if plan.get("urgent_actions"):
        st.markdown("#### 🚨 Urgent Clinical Actions")
        for u in plan["urgent_actions"]:
            st.error(f"**[{u['category']}]**: {u['message']}\n\n*Target: {u.get('target_goal', 'N/A')} | Timeline: {u['timeline']}*")

    if plan.get("biomarker_targets"):
        st.markdown("#### 🎯 Guideline Biomarker Targets")
        for b in plan["biomarker_targets"]:
            st.markdown(f"- **{b['biomarker']} Target**: `{b['goal']}` — *{b['rationale']}*")

    if plan.get("lifestyle_prescriptions"):
        st.markdown("#### 🥗 Lifestyle & Nutrition Prescriptions")
        for l in plan["lifestyle_prescriptions"]:
            st.markdown(f"- **{l['category']}**: {l['message']}")

st.caption("⚠️ **Medical Disclaimer**: " + report["disclaimer"])
