import streamlit as st
from PIL import Image
import tempfile
import os
import base64

from integration import (
    predict_disease, check_environmental_support, check_maturity_support,
    check_environmental_match, environmental_match_count,
    score_diseases, classify_diagnosis, explain_disease_rule, readable, symptom_lag_note,
    is_healthy_prediction, is_healthy_result, month_name,
    TREATMENTS, MATURITY_STAGES
)
from locations import TEA_PLANTATIONS
from datetime import date
from weather import get_weather, weather_period, AVERAGE_DAYS
from symptoms import score_symptoms, ALL_SYMPTOMS, SYMPTOM_INFO, symptom_label


@st.cache_data
def get_base64_image(image_path):
    with open(image_path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode()


BG_IMAGE_B64 = get_base64_image("assets/tea_bg.png")
LOGO_B64 = get_base64_image("assets/logo.png")
logo_img = Image.open("assets/logo.png")

st.set_page_config(
    page_title="TeaGuard",
    page_icon=logo_img,
    layout="centered",
)

# =========================================================
# THEME
# =========================================================
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

LIGHT = {
    "bg": "#F7F5EF", "card": "#FFFFFF", "text": "#1F2A1E", "subtext": "#46523F",
    "accent": "#3E7C4A", "accent_soft": "#E4F0E2", "border": "#DCE6D8",
    "sidebar": "#EFF3EA", "overlay": "rgba(255,255,255,0.72)",
    "panel": "#FFFFFF",
}
DARK = {
    "bg": "#121712", "card": "#1E251C", "text": "#F1F7EE", "subtext": "#C3D2BE",
    "accent": "#7BDB88", "accent_soft": "#26332A", "border": "#33422F",
    "sidebar": "#161C15", "overlay": "rgba(10,14,10,0.72)",
    "panel": "#192018",
}
T = DARK if st.session_state.dark_mode else LIGHT

# =========================================================
# ONE consolidated stylesheet
# =========================================================
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {{
    font-family: 'Poppins', sans-serif;
}}

.stApp {{
    background-color: {T["bg"]};
    background-image: linear-gradient({T["overlay"]}, {T["overlay"]}),
                       url("data:image/png;base64,{BG_IMAGE_B64}");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    background-repeat: no-repeat;
    color: {T["text"]};
}}
header[data-testid="stHeader"] {{ background: transparent; }}

/* Centred panel behind the main content. */
div[data-testid="stMainBlockContainer"] {{
    background-color: {T["panel"]};
    border: 1px solid {T["border"]};
    border-radius: 18px;
    box-shadow: 0 4px 24px rgba(0,0,0,0.18);
    max-width: min(736px, calc(100% - 2.5rem)) !important;
    margin: 2.5rem auto 2rem auto !important;
    padding-top: 2rem !important;
    padding-bottom: 2rem !important;
}}

section[data-testid="stSidebar"] {{
    background-color: {T["sidebar"]};
    border-right: 1px solid {T["border"]};
}}

h1, h2, h3, h4 {{ color: {T["text"]} !important; }}
p, span, label, .stCaption, div[data-testid="stCaptionContainer"], li {{
    color: {T["subtext"]} !important;
}}
.stMarkdown strong, .stMarkdown b {{ color: {T["text"]} !important; }}

div[data-testid="stVerticalBlockBorderWrapper"] {{
    background-color: {T["card"]} !important;
    border: 1px solid {T["border"]} !important;
    border-radius: 14px !important;
    padding: 10px 6px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.12);
}}

div[data-testid="stMetric"] {{
    background-color: {T["card"]};
    border: 1px solid {T["border"]};
    border-radius: 14px;
    padding: 14px 10px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.10);
}}
div[data-testid="stMetricValue"] {{
    color: {T["text"]} !important;
    font-size: clamp(1.05rem, 0.6rem + 1.2vw, 1.5rem) !important;
    line-height: 1.25 !important;
}}
div[data-testid="stMetricLabel"] {{ color: {T["subtext"]} !important; }}
/* Streamlit cuts long metric values off with an ellipsis; wrap them instead. */
div[data-testid="stMetric"], div[data-testid="stMetric"] * {{ min-width: 0; }}
div[data-testid="stMetricValue"], div[data-testid="stMetricValue"] *,
div[data-testid="stMetricLabel"], div[data-testid="stMetricLabel"] * {{
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
    overflow-wrap: break-word;
}}

div[data-testid="stExpander"] {{
    background-color: {T["card"]};
    border: 1px solid {T["border"]};
    border-radius: 14px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.10);
}}

div[data-testid="stAlert"] {{
    background-color: {T["card"]} !important;
    border: 1px solid {T["border"]} !important;
    border-radius: 14px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.12);
}}
div[data-testid="stAlert"] p {{ color: {T["text"]} !important; }}

section[data-testid="stFileUploaderDropzone"] {{
    background-color: {T["card"]} !important;
    border: 1.5px dashed {T["accent"]} !important;
    border-radius: 12px !important;
}}
section[data-testid="stFileUploaderDropzone"] * {{ color: {T["subtext"]} !important; }}
section[data-testid="stFileUploaderDropzone"] button {{
    background-color: {T["accent_soft"]} !important;
    color: {T["accent"]} !important;
    border: 1px solid {T["accent"]} !important;
}}

div[data-baseweb="select"] > div {{
    background-color: {T["card"]} !important;
    border: 1px solid {T["border"]} !important;
    color: {T["text"]} !important;
    border-radius: 10px !important;
}}
div[data-baseweb="select"] span {{ color: {T["text"]} !important; }}
ul[data-baseweb="menu"] {{ background-color: {T["card"]} !important; }}
ul[data-baseweb="menu"] li {{ color: {T["text"]} !important; }}
span[data-baseweb="tag"] {{ background-color: {T["accent"]} !important; }}
span[data-baseweb="tag"] span {{ color: #FFFFFF !important; }}

button[kind="primary"] {{
    background-color: {T["accent"]} !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}}
button[kind="primary"] p {{ color: #FFFFFF !important; }}

button[kind="secondary"] {{
    background-color: {T["card"]} !important;
    border: 1px solid {T["border"]} !important;
    border-radius: 10px !important;
}}
button[kind="secondary"] p {{ color: {T["text"]} !important; }}

hr {{ border-color: {T["border"]} !important; }}

/* ---- Sidebar brand block ---- */
.sidebar-brand {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-top: -8px;
    margin-bottom: 2px;
}}
.sidebar-brand img {{ width: 56px; height: 56px; object-fit: contain; }}
.sidebar-brand span {{
    font-size: 1.7rem;
    font-weight: 700;
    color: {T["text"]} !important;
    letter-spacing: -0.5px;
    line-height: 1;
}}
.sidebar-tagline {{
    font-size: 0.8rem;
    color: {T["subtext"]} !important;
    margin: 4px 0 14px 0;
}}

/* ---- Interactive step strip (replaces the old static hero) ---- */
.step-card {{
    background-color: {T["card"]};
    border: 1px solid {T["border"]};
    border-radius: 14px;
    padding: 16px 10px;
    text-align: center;
    height: 100%;
    transition: transform 0.15s ease, border-color 0.15s ease;
}}
.step-card:hover {{
    transform: translateY(-3px);
    border-color: {T["accent"]};
}}
.step-num {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 26px;
    height: 26px;
    border-radius: 50%;
    background-color: {T["accent_soft"]};
    color: {T["accent"]} !important;
    font-weight: 700;
    font-size: 0.85rem;
    margin-bottom: 8px;
}}
.step-title {{
    font-weight: 600;
    font-size: 0.88rem;
    color: {T["text"]} !important;
    margin: 2px 0 2px 0;
}}
.step-desc {{
    font-size: 0.75rem;
    color: {T["subtext"]} !important;
}}

/* ---- Empty-state card (replaces the plain info box) ---- */
.empty-state {{
    border: 1.5px dashed {T["accent"]};
    border-radius: 14px;
    padding: 28px 20px;
    text-align: center;
    margin-top: 4px;
}}
.empty-state .icon {{ font-size: 28px; margin-bottom: 8px; }}
.empty-state .title {{ color: {T["text"]} !important; font-weight: 600; font-size: 1rem; }}
.empty-state .desc {{ color: {T["subtext"]} !important; font-size: 0.85rem; margin-top: 3px; }}

/* ---- Explanation cards ---- */
.reason-card {{
    background-color: {T["card"]};
    border: 1px solid {T["border"]};
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
}}
.reason-card.support {{ border-left: 4px solid {T["accent"]}; border-radius: 0 12px 12px 0; }}
.reason-card.contradict {{ border-left: 4px solid #E0A030; border-radius: 0 12px 12px 0; }}
.reason-title {{
    font-weight: 600;
    color: {T["text"]} !important;
    margin-bottom: 6px;
    font-size: 0.95rem;
}}
.reason-item {{
    color: {T["subtext"]} !important;
    font-size: 0.88rem;
    margin: 3px 0;
}}
.conclusion-box {{
    background-color: {T["accent_soft"]};
    border: 1px solid {T["accent"]};
    border-radius: 12px;
    padding: 14px 16px;
    margin-top: 8px;
    color: {T["text"]} !important;
    font-size: 0.92rem;
    line-height: 1.5;
}}
.symptom-pill {{
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.8rem;
    margin: 3px 4px 3px 0;
}}
.symptom-pill.matched {{
    background-color: {T["accent_soft"]};
    color: {T["accent"]} !important;
    border: 1px solid {T["accent"]};
}}
.symptom-pill.missing {{
    background-color: {T["border"]};
    color: {T["subtext"]} !important;
}}
</style>
""", unsafe_allow_html=True)


# =========================================================
# Explanation parser
# =========================================================
def render_explanation(explanation_text):
    lines = explanation_text.split("\n")
    supporting, contradicting = [], []
    matched_symptoms, missing_symptoms = [], []
    conclusion = ""
    section = None

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("Supporting factors"):
            section = "support"
        elif stripped.startswith("Contradicting factors"):
            section = "contradict"
        elif stripped.startswith("Matched symptoms:"):
            matched_symptoms = [s.strip() for s in stripped.replace("Matched symptoms:", "").split(",") if s.strip()]
        elif stripped.startswith("Known symptoms NOT reported:"):
            missing_symptoms = [s.strip() for s in stripped.replace("Known symptoms NOT reported:", "").split(",") if s.strip()]
        elif stripped.startswith("CONCLUSION:"):
            conclusion = stripped.replace("CONCLUSION:", "").strip()
        elif stripped.startswith("+") and section == "support":
            supporting.append(stripped.lstrip("+ ").strip())
        elif stripped.startswith("-") and section == "contradict":
            contradicting.append(stripped.lstrip("- ").strip())

    col1, col2 = st.columns(2)

    with col1:
        card_html = '<div class="reason-card support"><div class="reason-title">✅ Supporting factors</div>'
        if supporting:
            for item in supporting:
                card_html += f'<div class="reason-item">• {item}</div>'
        else:
            card_html += '<div class="reason-item">None</div>'
        card_html += "</div>"
        st.markdown(card_html, unsafe_allow_html=True)

    with col2:
        card_html = '<div class="reason-card contradict"><div class="reason-title">⚠️ Contradicting factors</div>'
        if contradicting:
            for item in contradicting:
                card_html += f'<div class="reason-item">• {item}</div>'
        else:
            card_html += '<div class="reason-item">None</div>'
        card_html += "</div>"
        st.markdown(card_html, unsafe_allow_html=True)

    if matched_symptoms or missing_symptoms:
        pills_html = '<div style="margin: 6px 0 4px 0;">'
        for s in matched_symptoms:
            pills_html += f'<span class="symptom-pill matched">✓ {symptom_label(s)}</span>'
        for s in missing_symptoms:
            pills_html += f'<span class="symptom-pill missing">{symptom_label(s)}</span>'
        pills_html += "</div>"
        st.markdown(pills_html, unsafe_allow_html=True)

    if conclusion:
        st.markdown(f'<div class="conclusion-box">🧭 {conclusion}</div>', unsafe_allow_html=True)


# =========================================================
# SIDEBAR — brand now lives here, top-left
# =========================================================
with st.sidebar:
    st.markdown(f"""
    <div class="sidebar-brand">
        <img src="data:image/png;base64,{LOGO_B64}">
        <span>TeaGuard</span>
    </div>
    <div class="sidebar-tagline">Tea leaf disease diagnosis</div>
    """, unsafe_allow_html=True)

    st.toggle("🌙 Dark mode", key="dark_mode")
    st.divider()

    st.header("📋 Diagnosis inputs")

    st.subheader("1. Leaf image")
    uploaded_file = st.file_uploader("Upload a tea leaf photo", type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        st.image(uploaded_file, caption="Preview", width="stretch")
    photo_date = st.date_input(
        "Date the photo was taken", value=date.today(), max_value=date.today(),
        min_value=date(1950, 1, 1),
        help=f"Weather is averaged over the {AVERAGE_DAYS} days before this date.",
    )

    st.subheader("2. Plantation location")
    location_name = st.selectbox("Location", list(p["name"] for p in TEA_PLANTATIONS.values()))
    selected_site = next(p for p in TEA_PLANTATIONS.values() if p["name"] == location_name)

    st.subheader("3. Observed symptoms")
    st.caption("Optional — tick any that match what you see. Hover an item for a description.")
    user_symptoms = []
    for s in ALL_SYMPTOMS:
        label, desc = SYMPTOM_INFO.get(s, (s, ""))
        if st.checkbox(label, key=f"symptom_{s}", help=desc):
            user_symptoms.append(s)

    st.subheader("4. Leaf maturity")
    st.caption("Age of the affected leaf")
    maturity = st.radio(
        "Leaf maturity", MATURITY_STAGES,
        format_func=lambda stage: readable(stage).capitalize(),
        label_visibility="collapsed", horizontal=True,
    )

    st.divider()
    run_button = st.button("🔍 Run diagnosis", type="primary", use_container_width=True)

# =========================================================
# MAIN AREA — interactive step strip instead of a static hero
# =========================================================
steps = [
    ("1", "📷 Upload", "A clear photo of the affected leaf"),
    ("2", "📍 Locate", "Select the plantation region"),
    ("3", "🩺 Symptoms", "Tick what you visually observe"),
    ("4", "🔍 Diagnose", "Get a ranked, explained result"),
]
cols = st.columns(4)
for col, (num, title, desc) in zip(cols, steps):
    with col:
        st.markdown(f"""
        <div class="step-card">
            <div class="step-num">{num}</div>
            <div class="step-title">{title}</div>
            <div class="step-desc">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

st.write("")

# =========================================================
# RUN PIPELINE
# =========================================================
if run_button:
    if uploaded_file is None:
        st.error("⚠️ Please upload a leaf image in the sidebar before running a diagnosis.")
        st.stop()

    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        tmp.write(uploaded_file.getvalue())
        image_path = tmp.name

    progress = st.progress(0, text="Starting diagnosis...")
    month = photo_date.month
    progress.progress(20, text=f"Fetching {AVERAGE_DAYS} days of weather before {photo_date}...")
    try:
        humidity, temperature, sunshine_hours = get_weather(
            selected_site["lat"], selected_site["lon"], photo_date)
    except Exception as e:
        progress.empty()
        os.unlink(image_path)
        st.error(f"⚠️ Could not fetch weather data ({e}). Please check your internet "
                 f"connection and try again.")
        st.stop()

    progress.progress(50, text="Running CNN image analysis...")
    cnn_results = predict_disease(image_path)
    # A leaf is reported healthy only when the CNN's top class is Healthy AND no symptoms
    # were ticked; then the ontology checks are skipped. Reported symptoms always lead to
    # the full diagnosis, even when the CNN rated the leaf Healthy.
    healthy = is_healthy_result(cnn_results, user_symptoms)
    cnn_said_healthy = is_healthy_prediction(cnn_results)
    if not healthy:
        progress.progress(75, text="Checking environmental conditions against domain knowledge...")
        ontology_support = check_environmental_support(humidity, temperature, sunshine_hours, month)
        maturity_support = check_maturity_support(maturity)
        symptom_matches = score_symptoms(user_symptoms)
        environmental_matches = check_environmental_match(humidity, temperature, sunshine_hours, month)
        ranked = score_diseases(cnn_results, ontology_support, symptom_matches, maturity_support,
                                environmental_matches=environmental_matches)

    progress.progress(100, text="Done!")
    progress.empty()
    os.unlink(image_path)

    st.subheader("📊 Diagnosis snapshot")
    c1, c2, c3 = st.columns(3)
    c1.metric("Location", location_name, height="stretch")
    c2.metric("Month", month_name(month), height="stretch",
              help="Month of the photo date, checked against the monsoon season in the ontology.")
    c3.metric("Leaf maturity", readable(maturity).capitalize(), height="stretch")
    c4, c5, c6 = st.columns(3)
    c4.metric("Humidity (avg)", f"{humidity:g}%", height="stretch")
    c5.metric("Temperature (avg)", f"{temperature:g}°C", height="stretch")
    c6.metric("Sunshine (avg)", f"{sunshine_hours:g} h/day", height="stretch")
    start, end = weather_period(photo_date)
    st.caption(f"Weather is the average of the {AVERAGE_DAYS} days before the photo date "
               f"({start:%d %b %Y} – {end:%d %b %Y}).")

    st.divider()

    st.subheader("🔍 Visual analysis")
    with st.container(border=True):
        for disease, prob in sorted(cnn_results.items(), key=lambda x: -x[1]):
            st.markdown(f"""
            <div style="margin-bottom: 14px;">
                <div style="display:flex; justify-content:space-between; margin-bottom:4px;">
                    <span style="font-weight:600; color:{T["text"]};">{disease}</span>
                    <span style="color:{T["subtext"]};">{prob:.1%}</span>
                </div>
                <div style="background-color:{T["border"]}; border-radius:8px; height:10px; overflow:hidden;">
                    <div style="background-color:{T["accent"]}; width:{prob*100}%; height:100%; border-radius:8px;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    if healthy:
        st.divider()
        st.subheader("📝 Result")
        st.success(f"**No disease detected** (Healthy, {cnn_results['Healthy']:.1%} confidence)",
                   icon="🍃")
        with st.container(border=True):
            st.markdown("**Recommendation**")
            for step in TREATMENTS.get("Healthy", ["No treatment is needed."]):
                st.write(f"- {step}")
        st.stop()

    top_disease = next(iter(ranked))
    top_info = ranked[top_disease]
    top_disease_class = top_disease + "_Disease"

    if cnn_said_healthy:
        st.info(f"The image model rated this leaf Healthy ({cnn_results['Healthy']:.1%}), but "
                f"symptoms were reported, so the diseases are ranked using all the evidence.",
                icon="🩺")

    st.subheader("🏆 Final ranked diagnosis")
    with st.container(border=True):
        for disease, info in ranked.items():
            is_top = disease == top_disease
            icon = "✅" if info["environmental_support"] else "⚠️"
            maturity_icon = "✅" if info["maturity_support"] else "⚠️"
            label = f"{'⭐ ' if is_top else ''}**{disease}** — {info['final_score']:.1%} overall"
            met, total = environmental_match_count(disease + "_Disease", environmental_matches)
            env_text = ("environmentally supported" if info["environmental_support"]
                        else f"environment {met}/{total} conditions met")
            st.write(f"{label}  \n{icon} CNN {info['cnn_confidence']:.1%} · "
                     f"{env_text} · "
                     f"symptom match {info['symptom_score']:.0%} · "
                     f"{maturity_icon} {'maturity supported' if info['maturity_support'] else 'no maturity support'}")

    st.divider()

    st.subheader("🔎 Why this diagnosis?")
    explanation = explain_disease_rule(
        top_disease_class, humidity, temperature, sunshine_hours,
        maturity=maturity, reported_symptoms=user_symptoms, month=month
    )
    with st.container(border=True):
        render_explanation(explanation)
        with st.expander("View raw reasoning text"):
            st.code(explanation, language=None)

    st.divider()

    st.subheader("📝 Result")

    level, unmet = classify_diagnosis(top_info)

    if level == "confirmed":
        st.success(f"**Diagnosis confirmed: {top_disease}**", icon="✅")

    elif level == "possible":
        st.warning(
            f"**Possible {top_disease}** ({top_info['cnn_confidence']:.1%} CNN confidence, "
            f"{top_info['symptom_score']:.0%} symptom match) — not confirmed because: "
            f"{'; '.join(unmet)}.",
            icon="⚠️",
        )
        if not top_info["environmental_support"]:
            st.info(f"Weather is only one line of evidence — {symptom_lag_note(top_disease)}", icon="💡")

    else:
        st.warning(
            f"**Diagnosis uncertain** (top candidate: {top_disease}). Not enough evidence even "
            f"for a possible diagnosis: {'; '.join(unmet)}. Professional inspection is recommended.",
            icon="❓",
        )

    # Treatment for the best-ranked result, whatever its confidence level.
    with st.container(border=True):
        st.markdown(f"**Recommended treatment for {top_disease}**")
        if level != "confirmed":
            st.caption(f"Based on the most likely result ({level}, {top_info['final_score']:.1%} "
                       f"overall). Verify the diagnosis before applying chemical treatments.")
        for step in TREATMENTS.get(top_disease, ["No treatment data available."]):
            st.write(f"- {step}")

else:
    st.markdown("""
    <div class="empty-state">
        <div class="icon">🍃</div>
        <div class="title">Ready when you are</div>
        <div class="desc">Fill in the sidebar and click Run diagnosis to begin</div>
    </div>
    """, unsafe_allow_html=True)