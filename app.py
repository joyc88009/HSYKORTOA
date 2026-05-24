from __future__ import annotations

import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from model.predict import artifacts_available, predict_patient
from model.train_model import train
from utils.database import save_assessment
from utils.features import CATEGORICAL_OPTIONS, default_patient
from utils.reports import DISCLAIMER, export_pdf
from utils.rules import aaos_inspired_scores, clinical_summary

st.set_page_config(page_title="Kneartrose decision-support", page_icon="🦵", layout="wide")

st.markdown(
    """
    <style>
    .main .block-container {padding-top: 1.5rem; max-width: 1280px;}
    .metric-card {border: 1px solid #d8dee8; border-radius: 8px; padding: 14px; background: #ffffff;}
    .disclaimer {border-left: 4px solid #2f6fed; padding: 10px 12px; background: #f4f7fb; color: #1f2937;}
    </style>
    """,
    unsafe_allow_html=True,
)


def configured_password() -> str:
    try:
        secret_password = st.secrets.get("APP_PASSWORD", "")
    except Exception:
        secret_password = ""
    return str(os.getenv("APP_PASSWORD", "") or secret_password).strip()


def require_password() -> None:
    public_password = configured_password()
    if not public_password:
        st.warning("APP_PASSWORD er ikke satt. Ikke eksponer denne appen uten passord.")
        return

    if st.session_state.get("authenticated"):
        return

    st.title("Kneartrose decision-support")
    st.markdown(f"<div class='disclaimer'>{DISCLAIMER}</div>", unsafe_allow_html=True)
    with st.form("login"):
        password = st.text_input("Passord", type="password")
        submitted = st.form_submit_button("Apne vurdering")

    if submitted:
        if password == public_password:
            st.session_state["authenticated"] = True
            st.rerun()
        st.error("Feil passord.")

    st.stop()


def probability_gauge(label: str, value: float) -> go.Figure:
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value * 100,
            number={"suffix": "%"},
            title={"text": label},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#2f6fed"},
                "steps": [
                    {"range": [0, 45], "color": "#f7d7d7"},
                    {"range": [45, 70], "color": "#fff0bf"},
                    {"range": [70, 100], "color": "#d8f3dc"},
                ],
            },
        )
    )
    fig.update_layout(height=230, margin=dict(l=20, r=20, t=40, b=15))
    return fig


def koos_radar(patient: dict) -> go.Figure:
    labels = ["Pain", "Symptoms", "ADL", "Sport", "QoL"]
    values = [patient["koos_pain"], patient["koos_symptoms"], patient["koos_adl"], patient["koos_sport"], patient["koos_qol"]]
    fig = go.Figure(go.Scatterpolar(r=values + [values[0]], theta=labels + [labels[0]], fill="toself", name="KOOS"))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])), height=330, margin=dict(l=25, r=25, t=30, b=20))
    return fig


def shap_bar(top_features: list[tuple[str, float]]) -> go.Figure:
    data = pd.DataFrame(top_features[:10], columns=["Variabel", "SHAP"])
    data["Retning"] = data["SHAP"].apply(lambda x: "Oker estimat" if x >= 0 else "Senker estimat")
    fig = px.bar(data.iloc[::-1], x="SHAP", y="Variabel", color="Retning", orientation="h", color_discrete_map={"Oker estimat": "#2f6fed", "Senker estimat": "#d94841"})
    fig.update_layout(height=360, margin=dict(l=10, r=10, t=25, b=25), legend_title_text="")
    return fig


defaults = default_patient()
require_password()

with st.sidebar:
    st.title("Pasientdata")
    st.caption("Alle felt er syntetiske/kliniske input til lokal MVP.")

    st.subheader("Demografi")
    patient = {
        "age": st.number_input("Alder", 18, 100, defaults["age"]),
        "sex": st.selectbox("Kjonn", CATEGORICAL_OPTIONS["sex"], index=0),
        "bmi": st.number_input("BMI", 15.0, 60.0, defaults["bmi"], step=0.5),
        "smoking": st.selectbox("Royking", CATEGORICAL_OPTIONS["smoking"]),
        "diabetes": st.checkbox("Diabetes", defaults["diabetes"]),
    }

    st.subheader("Historikk")
    patient.update(
        {
            "prior_meniscus_surgery": st.checkbox("Tidligere meniskoperasjon", defaults["prior_meniscus_surgery"]),
            "prior_acl_surgery": st.checkbox("ACL-operasjon", defaults["prior_acl_surgery"]),
            "prior_physiotherapy": st.checkbox("Tidligere fysioterapi", defaults["prior_physiotherapy"]),
            "prior_injections": st.checkbox("Tidligere injeksjoner", defaults["prior_injections"]),
            "symptom_duration_months": st.slider("Symptomvarighet (mnd)", 0, 180, defaults["symptom_duration_months"]),
        }
    )

    st.subheader("Objektive funn")
    patient.update(
        {
            "arom_flexion": st.slider("AROM fleksjon", 40, 150, defaults["arom_flexion"]),
            "arom_extension_deficit": st.slider("Ekstensjonsdefisit", 0, 35, defaults["arom_extension_deficit"]),
            "effusion": st.selectbox("Effusjon", CATEGORICAL_OPTIONS["effusion"], index=1),
            "instability": st.selectbox("Instabilitet", CATEGORICAL_OPTIONS["instability"]),
            "varus_valgus": st.selectbox("Varus/valgus", CATEGORICAL_OPTIONS["varus_valgus"], index=1),
            "mechanical_symptoms": st.selectbox("Mekaniske symptomer", CATEGORICAL_OPTIONS["mechanical_symptoms"], index=1),
            "walking_distance_m": st.slider("Gangdistanse (m)", 0, 5000, defaults["walking_distance_m"], step=50),
            "night_pain": st.checkbox("Nattlige smerter", defaults["night_pain"]),
        }
    )

    st.subheader("PROMs")
    patient.update(
        {
            "koos_pain": st.slider("KOOS Pain", 0, 100, defaults["koos_pain"]),
            "koos_symptoms": st.slider("KOOS Symptoms", 0, 100, defaults["koos_symptoms"]),
            "koos_adl": st.slider("KOOS ADL", 0, 100, defaults["koos_adl"]),
            "koos_sport": st.slider("KOOS Sport", 0, 100, defaults["koos_sport"]),
            "koos_qol": st.slider("KOOS QoL", 0, 100, defaults["koos_qol"]),
            "oks": st.slider("OKS", 0, 48, defaults["oks"]),
            "nrs_pain": st.slider("NRS smerte", 0, 10, defaults["nrs_pain"]),
        }
    )

    st.subheader("Radiologi")
    patient.update(
        {
            "kl_grade": st.slider("Kellgren-Lawrence", 0, 4, defaults["kl_grade"]),
            "bone_on_bone": st.checkbox("Bone-on-bone", defaults["bone_on_bone"]),
            "pf_oa": st.checkbox("PF artrose", defaults["pf_oa"]),
            "alignment": st.selectbox("Alignment", CATEGORICAL_OPTIONS["alignment"], index=1),
            "mri_degenerative_meniscus": st.checkbox("MR degenerativ menisk", defaults["mri_degenerative_meniscus"]),
            "cartilage_grade": st.slider("Bruskskadegrad", 0, 4, defaults["cartilage_grade"]),
        }
    )

st.title("Kneartrose og degenerative kneproblemer")
st.markdown(f"<div class='disclaimer'>{DISCLAIMER}</div>", unsafe_allow_html=True)

if not artifacts_available():
    with st.spinner("Forbereder eksempelmodell for forste oppstart..."):
        train()

predictions, top_features, encoded_row = predict_patient(patient)
rules = aaos_inspired_scores(patient)
summary = clinical_summary(patient, predictions, rules, top_features)

cols = st.columns(4)
for col, key, label in zip(cols, ["PASS", "MCID", "residual_pain", "satisfaction"], ["PASS", "MCID", "Residual pain", "Tilfredshet"]):
    col.plotly_chart(probability_gauge(label, predictions[key]), use_container_width=True)

st.subheader("AAOS-inspirert appropriateness")
a, b, c, d = st.columns(4)
a.metric("TKA", f"{rules['tka_score']}/9", rules["tka_band"])
b.metric("UKA", f"{rules['uka_score']}/9", rules["uka_band"])
c.metric("Konservativ", f"{rules['conservative_score']}/9", rules["conservative_band"])
d.metric("Indikasjonsscore", f"{rules['indication_score']}/9")

left, right = st.columns([1, 1])
with left:
    st.subheader("KOOS-profil")
    st.plotly_chart(koos_radar(patient), use_container_width=True)
with right:
    st.subheader("Explainable AI")
    st.plotly_chart(shap_bar(top_features), use_container_width=True)

st.subheader("Klinisk oppsummering")
st.write(summary)

actions = st.columns([1, 1, 4])
if actions[0].button("Lagre vurdering"):
    assessment_id = save_assessment(patient, predictions, rules, summary)
    st.success(f"Vurdering lagret i SQLite med ID {assessment_id}.")

if actions[1].button("Eksporter PDF"):
    pdf_path = export_pdf(patient, predictions, rules, summary, top_features)
    st.success(f"PDF eksportert: {pdf_path}")
