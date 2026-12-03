import pickle
from pathlib import Path
import pandas as pd
import streamlit as st
from features import add_features, RAW, SOURCE

st.set_page_config(page_title="InsuliSense", page_icon="🩺", layout="centered")


st.markdown("""
<style>
:root {
    --card:#ffffff; --border:#e2e8f0; --text:#1e293b; --muted:#64748b;
    --chip:#f1f5f9; --track:#e8ecf3; --shadow:rgba(30,41,59,.08);
    --note-bg:#fffbeb; --note-border:#fde68a; --note-text:#92400e;
}
@media (prefers-color-scheme: dark) {
    :root {
        --card:#1c2330; --border:#2f3a4b; --text:#e8edf5; --muted:#9fb0c5;
        --chip:#263043; --track:#344155; --shadow:rgba(0,0,0,.35);
        --note-bg:#3a2f12; --note-border:#6b5417; --note-text:#fcd34d;
    }
}
#MainMenu, footer, header {visibility: hidden;}
.block-container {max-width: 820px; padding-top: 1.5rem; padding-bottom: 3rem;}

.hero {
    background: linear-gradient(135deg, #0f766e 0%, #14b8a6 55%, #6366f1 100%);
    border-radius: 24px; padding: 2.2rem 2rem; margin-bottom: 1.4rem;
    box-shadow: 0 12px 30px rgba(15,118,110,.25);
}
.hero h1 {margin: 0; padding: 0; line-height: 1.15; font-size: 2.4rem; font-weight: 800; color: #ffffff;}
.hero p  {margin: .6rem 0 .9rem; font-size: 1.05rem; color: #ffffff; opacity: .95;}
.pills span {
    display: inline-block; background: rgba(255,255,255,.22); color: #ffffff;
    border-radius: 999px; padding: .3rem .85rem; margin: .2rem .4rem 0 0;
    font-size: .85rem; font-weight: 600;
}
.section {color: var(--muted); font-size: .8rem; font-weight: 700; letter-spacing: .08em;
    text-transform: uppercase; margin: .2rem 0 .4rem;}

div[data-baseweb="input"], div[data-baseweb="select"] > div {
    background: var(--chip) !important; border: 1px solid var(--border) !important;
    border-radius: 12px !important;
}
div[data-baseweb="base-input"], div[data-baseweb="input"] input, div[data-baseweb="select"] input {
    background: transparent !important; color: var(--text) !important;
}
div[data-baseweb="select"] div {color: var(--text) !important;}
div[data-testid="stNumberInput"] button {background: transparent !important; color: var(--text) !important;}
div[data-baseweb="input"]:focus-within, div[data-baseweb="select"] > div:focus-within {
    border-color: #14b8a6 !important; box-shadow: 0 0 0 3px rgba(20,184,166,.25) !important;
}
.tips {text-align: left; margin-top: 1.2rem;}
.tips h4 {margin: 0 0 .6rem; color: var(--text);}

div[data-testid="stForm"] {
    background: var(--card); border: 1px solid var(--border); border-radius: 20px;
    padding: 1.6rem; box-shadow: 0 6px 20px var(--shadow);
}
div[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(135deg, #0f766e, #14b8a6); color: #ffffff; border: none;
    border-radius: 14px; padding: .8rem 1rem; font-size: 1.05rem; font-weight: 700;
}
div[data-testid="stFormSubmitButton"] button:hover {filter: brightness(1.1); color: #ffffff;}

.result {
    background: var(--card); border: 1px solid var(--border); border-radius: 24px; padding: 1.8rem;
    margin-top: 1.4rem; text-align: center; box-shadow: 0 6px 20px var(--shadow);
}
.ring {
    width: 170px; height: 170px; border-radius: 50%; margin: 0 auto 1rem;
    display: flex; align-items: center; justify-content: center;
}
.ring-inner {
    width: 128px; height: 128px; border-radius: 50%; background: var(--card);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
}
.ring-inner b {font-size: 2.1rem; color: var(--text); line-height: 1;}
.ring-inner span {font-size: .8rem; color: var(--muted);}
.badge {
    display: inline-block; padding: .4rem 1.1rem; border-radius: 999px;
    font-weight: 700; font-size: 1.05rem; color: #ffffff;
}
.result p {color: var(--muted);}
.factors {text-align: left; margin-top: 1.4rem;}
.factors h4 {margin: 0 0 .6rem; color: var(--text);}
.chip {
    background: var(--chip); border-radius: 14px; padding: .7rem 1rem; margin-bottom: .5rem;
    color: var(--text); font-size: .95rem;
}
.note {
    background: var(--note-bg); border: 1px solid var(--note-border); color: var(--note-text);
    border-radius: 14px; padding: .9rem 1.1rem; margin-top: 1.2rem; font-size: .9rem; text-align: left;
}
.foot {text-align: center; color: var(--muted); font-size: .8rem; margin-top: 2rem;}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_model():
    path = Path(__file__).parent / "model.pkl"
    with open(path, "rb") as f:
        return pickle.load(f)


def predict(age, is_female, height_cm, weight_kg, waist_cm, hba1c):
    saved = load_model()
    bmi = weight_kg / (height_cm / 100) ** 2
    row = pd.DataFrame([[age, is_female, bmi, waist_cm, hba1c]], columns=RAW)
    row = add_features(row)[saved["features"]]
    scaled = saved["scaler"].transform(row)
    prob = saved["model"].predict_proba(scaled)[0][1]


    totals = {}
    for name, c in zip(saved["features"], saved["model"].coef_[0] * scaled[0]):
        key = SOURCE.get(name, name)
        totals[key] = totals.get(key, 0) + c
    return prob, bmi, list(totals.items())


st.markdown("""
<div class="hero">
  <h1>🩺 InsuliSense</h1>
  <p>Estimate your risk of insulin resistance using simple measurements.</p>
  <div class="pills"><span>⏱ 30 seconds</span><span>🧪 Only HbA1c needed</span></div>
</div>
""", unsafe_allow_html=True)

with st.form("inputs"):
    st.markdown('<div class="section">About you</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    age = c1.number_input("Age (years)", min_value=18, max_value=100, value=30)
    sex = c2.selectbox("Sex", ["Female", "Male"])

    st.markdown('<div class="section">Your body</div>', unsafe_allow_html=True)
    c3, c4 = st.columns(2)
    height = c3.number_input("Height (cm)", min_value=120, max_value=220, value=165)
    weight = c4.number_input("Weight (kg)", min_value=30, max_value=250, value=70)
    c5, c6 = st.columns(2)
    waist = c5.number_input("Waist (cm)", min_value=40, max_value=200, value=85,
                            help="Measure around your belly, at the level of the navel.")
    hba1c = c6.number_input("HbA1c (%)", min_value=3.0, max_value=15.0, value=5.4, step=0.1,
                            help="The 3-month average blood sugar test.")
    submitted = st.form_submit_button("Check my risk  →", use_container_width=True)

if submitted:
    prob, bmi, contrib = predict(age, 1 if sex == "Female" else 0,
                                 height, weight, waist, hba1c)

    if prob < 0.35:
        label, color, msg = "Low risk", "#16a34a", "Your measurements look reassuring."
    elif prob < 0.65:
        label, color, msg = "Moderate risk", "#f59e0b", "Some of your measurements are worth watching."
    else:
        label, color, msg = "High risk", "#dc2626", "Your measurements suggest a higher chance of insulin resistance."

    tips = {
        "BMI": f"Your BMI ({bmi:.1f}) raised your estimated risk.",
        "Waist": "Your waist circumference raised your estimated risk. Belly fat matters most.",
        "HbA1c": "Your HbA1c level raised your estimated risk.",
        "Age": "Your age raised your estimated risk.",
        "Female": "Your sex slightly raised your estimated risk.",
    }
    advice = {
        "Low risk": ["Keep up your current habits.", "Stay active and keep a balanced diet."],
        "Moderate risk": ["Aim for regular daily movement, such as a 30-minute walk.",
                          "Cut back on sugary drinks and snacks.",
                          "Re-check your measurements in a few months."],
        "High risk": ["Book a visit with a doctor for a proper blood test.",
                      "Reduce sugary drinks and refined carbs.",
                      "Regular exercise and a smaller waist size can help a lot."],
    }[label]
    tips_html = "".join(f'<div class="chip">✔ {t}</div>' for t in advice)
    up = sorted([c for c in contrib if c[1] > 0.1], key=lambda t: -t[1])[:2]
    if up:
        factors = "".join(f'<div class="chip">▲ {tips[n]}</div>' for n, _ in up)
    else:
        factors = '<div class="chip">✔ None of your measurements pushed your risk up noticeably.</div>'

    html = f"""
    <div class="result">
      <div class="ring" style="background: conic-gradient({color} {prob*100:.0f}%, var(--track) 0);">
        <div class="ring-inner"><b>{prob:.0%}</b><span>estimated risk</span></div>
      </div>
      <div class="badge" style="background:{color};">{label}</div>
      <p style="margin-top:.8rem;">{msg}</p>
      <div class="factors"><h4>What affected your result</h4>{factors}</div>
      <div class="tips"><h4>What you can do</h4>{tips_html}</div>
      <div class="note"><b>Not a diagnosis.</b> This is an estimate for awareness only.
      If your risk is moderate or high, talk to a doctor about a proper blood test.</div>
    </div>
    """

    html = "\n".join(line.strip() for line in html.splitlines())
    st.markdown(html, unsafe_allow_html=True)


