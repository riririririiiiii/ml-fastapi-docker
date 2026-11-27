import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="Heart Failure Risk",
    page_icon="🫀",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=swap');

:root {
    --ink: #3B2124;
    --muted: #8A6E70;
    --line: #F0D8D5;
    --accent: #D4505B;
    --accent-dark: #B93C48;
    --red: #B3263A;
    --red-soft: #FBE2E1;
    --red-line: #F2BDBB;
    --green: #2E7D5B;
    --green-soft: #E1F3E8;
    --green-line: #B9DEC8;
}

.stApp, .stApp p, .stApp label, .stApp input, .stApp button,
.stApp [data-testid="stMarkdownContainer"] {
    font-family: 'Figtree', -apple-system, 'Segoe UI', Roboto, sans-serif;
}
.stApp { background: #FFF9F8; color: var(--ink); }

#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
[data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none; }

.block-container { max-width: 1280px; padding: 1.2rem 2rem 1rem 2rem; }
.block-container [data-testid="stVerticalBlock"] { gap: 0.7rem; }

/* header */
.title-row { display: flex; align-items: center; gap: 1rem; }
.page-title { font-size: 1.7rem; font-weight: 800; letter-spacing: -0.02em; margin: 0; line-height: 1.15; }
.ecg { flex: none; }
.page-sub { color: var(--muted); font-size: 0.93rem; margin: 0.2rem 0 1.1rem 0; }
.status {
    display: inline-flex; align-items: center; gap: 0.5rem; float: right;
    padding: 0.3rem 0.8rem; border: 1px solid var(--line); border-radius: 999px;
    font-size: 0.85rem; font-weight: 600; background: #fff;
}
.status i { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
.status.on i { background: #2E9E6B; }
.status.off i { background: var(--red); }

/* form cards */
[class*="st-key-card"] {
    border: 1px solid var(--line);
    border-radius: 14px;
    padding: 1rem 1.2rem 0.8rem 1.2rem;
    background: #FFFFFF;
}
.card-title { font-size: 1.05rem; font-weight: 700; margin: 0 0 0.4rem 0; }

[data-testid="stWidgetLabel"] p { font-size: 0.9rem; font-weight: 600; color: var(--ink); }
[data-baseweb="input"], [data-baseweb="base-input"] { border-radius: 10px; }
[data-testid="stNumberInput"] input { font-size: 0.95rem; padding-top: 0.4rem; padding-bottom: 0.4rem; }

.fld { font-size: 0.9rem; font-weight: 600; margin-bottom: -0.35rem; }
[data-testid="stSliderThumbValue"] { display: none; }

/* submit button */
.stButton button {
    height: 2.9rem; font-size: 1rem; font-weight: 700;
    border-radius: 12px; background: var(--accent); border: none; color: #fff;
}
.stButton button:hover { background: var(--accent-dark); color: #fff; }
.stButton button:focus-visible { outline: 3px solid #F2B4BA; outline-offset: 2px; }
[data-testid="stForm"] { border: none; padding: 0; }

/* result */
.result { border: 1px solid var(--line); border-radius: 14px; padding: 1.2rem 1.4rem; }
.result.high { background: var(--red-soft); border-color: var(--red-line); }
.result.low { background: var(--green-soft); border-color: var(--green-line); }
.r-level { display: flex; align-items: center; gap: 0.55rem; font-size: 1.1rem; font-weight: 700; }
.high .r-level { color: var(--red); }
.low .r-level { color: var(--green); }
.r-prob { font-size: 3.2rem; font-weight: 800; letter-spacing: -0.04em; line-height: 1; margin: 0.6rem 0 0.2rem 0; }
.r-prob span { font-size: 1.4rem; font-weight: 700; margin-left: 0.15rem; }
.r-sub { color: var(--muted); font-size: 0.9rem; margin-bottom: 1.1rem; }
.gauge { position: relative; height: 12px; background: rgba(59, 33, 36, 0.10); border-radius: 999px; }
.gauge .fill { height: 12px; border-radius: 999px; }
.high .fill { background: var(--red); } .low .fill { background: var(--green); }
.gauge .tick { position: absolute; left: 50%; top: -5px; width: 2px; height: 22px; background: var(--ink); }
.scale { display: flex; justify-content: space-between; margin-top: 0.55rem; font-size: 0.8rem; color: var(--muted); }

.values { margin-top: 1rem; border: 1px solid var(--line); border-radius: 14px; padding: 0.2rem 1.1rem; background: #fff; }
.values .row { display: flex; justify-content: space-between; gap: 1rem; padding: 0.4rem 0; border-bottom: 1px solid var(--line); font-size: 0.88rem; }
.values .row:last-child { border-bottom: none; }
.values .k { color: var(--muted); }
.values .v { font-weight: 600; text-align: right; }

.empty {
    border: 1.5px dashed #E8C3BF; border-radius: 14px; padding: 1.6rem 1.4rem;
    color: var(--muted); font-size: 0.93rem; line-height: 1.5; background: #fff;
}
.empty b { color: var(--ink); font-size: 1.02rem; display: block; margin-bottom: 0.3rem; }
.note { color: var(--muted); font-size: 0.8rem; margin-top: 0.4rem; }

[data-testid="stExpander"] { margin-top: 1rem; border-radius: 10px; background: #fff; }

@media (max-width: 900px) {
    .block-container { padding: 1.2rem 1rem 1.5rem 1rem; }
    .page-title { font-size: 1.4rem; }
    .ecg { display: none; }
    .status { float: none; margin-top: 0.6rem; }
    .r-prob { font-size: 2.8rem; }
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

ECG = (
    '<svg class="ecg" width="120" height="34" viewBox="0 0 120 34" fill="none" '
    'stroke="#D4505B" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M2 18 H34 L40 8 L47 28 L54 3 L60 22 L65 18 H118"/></svg>'
)
HEART = (
    '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor">'
    '<path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.3 2.8 4.5 6.5 4.5c2 0 3.7 1.1 5.5 3 '
    '1.8-1.9 3.5-3 5.5-3 3.7 0 5.6 3.8 4.1 7.3C19.5 16.4 12 21 12 21z"/></svg>'
)


@st.cache_data(ttl=5)
def api_online() -> bool:
    try:
        requests.get(f"{API_URL}/", timeout=2).raise_for_status()
        return True
    except requests.exceptions.RequestException:
        return False


# ---------- header ----------
head_left, head_right = st.columns([3, 1], vertical_alignment="center")
with head_left:
    st.markdown(
        f"""
        <div class="title-row"><h1 class="page-title">Heart failure risk</h1>{ECG}</div>
        <p class="page-sub">Enter a patient's clinical data to estimate the risk of a death event.</p>
        """,
        unsafe_allow_html=True,
    )
with head_right:
    online = api_online()
    st.markdown(
        f'<div class="status {"on" if online else "off"}"><i></i>'
        f'API {"online" if online else "offline"}</div>',
        unsafe_allow_html=True,
    )

left, right = st.columns([3, 1.5], gap="large")

# ---------- form ----------
def synced(label, key, lo, hi, default, step=1, fmt=None):
    """Slider and number input bound to one value: change either, the other follows."""
    sk, nk = f"{key}_s", f"{key}_n"
    if sk not in st.session_state:
        st.session_state[sk] = default
        st.session_state[nk] = default

    def to_input():
        st.session_state[nk] = st.session_state[sk]

    def to_slider():
        st.session_state[sk] = st.session_state[nk]

    st.markdown(f'<div class="fld">{label}</div>', unsafe_allow_html=True)
    c_slider, c_input = st.columns([3, 1.4], vertical_alignment="center")
    with c_slider:
        st.slider(
            label, min_value=lo, max_value=hi, step=step, key=sk,
            on_change=to_input, label_visibility="collapsed",
        )
    with c_input:
        st.number_input(
            label, min_value=lo, max_value=hi, step=step, key=nk,
            on_change=to_slider, label_visibility="collapsed", format=fmt,
        )
    return st.session_state[sk]


with left:
    col_a, col_b = st.columns(2, gap="medium")

    with col_a:
        with st.container(key="card_patient"):
            st.markdown('<div class="card-title">Patient</div>', unsafe_allow_html=True)
            age = synced("Age (years)", "age", 20, 100, 60)
            sex = st.segmented_control(
                "Sex", ["Female", "Male"], default="Female", width="stretch"
            )

        with st.container(key="card_history"):
            st.markdown('<div class="card-title">Medical history</div>', unsafe_allow_html=True)
            conditions = st.pills(
                "Conditions",
                ["Anaemia", "Diabetes", "High blood pressure", "Smoking"],
                selection_mode="multi",
                label_visibility="collapsed",
            )

    with col_b:
        with st.container(key="card_tests"):
            st.markdown(
                '<div class="card-title">Heart function and blood tests</div>',
                unsafe_allow_html=True,
            )
            ejection_fraction = synced("Ejection fraction (%)", "ef", 10, 80, 38)
            serum_sodium = synced("Serum sodium (mEq/L)", "na", 110, 150, 137)
            serum_creatinine = synced(
                "Serum creatinine (mg/dL)", "cr", 0.5, 10.0, 1.0, step=0.1, fmt="%.1f"
            )
            n1, n2 = st.columns(2)
            with n1:
                creatinine_phosphokinase = st.number_input(
                    "CPK (mcg/L)", min_value=1, max_value=10000, value=582
                )
            with n2:
                platelets = st.number_input(
                    "Platelets (kp/mL)",
                    min_value=10000.0, max_value=1000000.0, value=265000.0, step=1000.0,
                )

    submitted = st.button("Estimate risk", type="primary", width="stretch")

# ---------- call API ----------
if submitted:
    conditions = conditions or []
    payload = {
        "age": float(age),
        "anaemia": int("Anaemia" in conditions),
        "creatinine_phosphokinase": int(creatinine_phosphokinase),
        "diabetes": int("Diabetes" in conditions),
        "ejection_fraction": int(ejection_fraction),
        "high_blood_pressure": int("High blood pressure" in conditions),
        "platelets": float(platelets),
        "serum_creatinine": float(serum_creatinine),
        "serum_sodium": int(serum_sodium),
        "sex": int(sex == "Male"),
        "smoking": int("Smoking" in conditions),
    }
    try:
        response = requests.post(f"{API_URL}/predict", json=payload, timeout=10)
        response.raise_for_status()
        st.session_state["last"] = {"payload": payload, "result": response.json(), "error": None}
    except requests.exceptions.ConnectionError:
        st.session_state["last"] = {
            "error": f"Cannot reach the API at {API_URL}. Start it with: uvicorn main:app --reload"
        }
    except requests.exceptions.RequestException as error:
        st.session_state["last"] = {"error": f"The API returned an error: {error}"}

# ---------- result ----------
with right:
    last = st.session_state.get("last")

    if last is None:
        st.markdown(
            """
            <div class="empty">
                <b>No estimate yet</b>
                Fill in the patient's data and press Estimate risk. The result appears here.
            </div>
            """,
            unsafe_allow_html=True,
        )
    elif last["error"]:
        st.error(last["error"])
    else:
        payload, result = last["payload"], last["result"]
        is_high = result["prediction"] == 1
        level = "high" if is_high else "low"
        percent = result["death_probability"] * 100

        st.markdown(
            f"""
            <div class="result {level}">
                <div class="r-level">{HEART}{"High risk" if is_high else "Low risk"}</div>
                <div class="r-prob">{percent:.1f}<span>%</span></div>
                <div class="r-sub">estimated probability of a death event</div>
                <div class="gauge">
                    <div class="fill" style="width: {percent:.1f}%"></div>
                    <div class="tick"></div>
                </div>
                <div class="scale"><span>0%</span><span>Model threshold 50%</span><span>100%</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        history = [
            name
            for name, key in [
                ("Anaemia", "anaemia"),
                ("Diabetes", "diabetes"),
                ("High blood pressure", "high_blood_pressure"),
                ("Smoking", "smoking"),
            ]
            if payload[key]
        ]
        rows = [
            ("Age", f"{payload['age']:.0f} years"),
            ("Sex", "Male" if payload["sex"] else "Female"),
            ("Ejection fraction", f"{payload['ejection_fraction']}%"),
            ("Serum sodium", f"{payload['serum_sodium']} mEq/L"),
            ("Serum creatinine", f"{payload['serum_creatinine']:.1f} mg/dL"),
            ("Creatinine phosphokinase", f"{payload['creatinine_phosphokinase']} mcg/L"),
            ("Platelets", f"{payload['platelets']:,.0f}"),
            ("History", ", ".join(history) if history else "None"),
        ]
        rows_html = "".join(
            f'<div class="row"><span class="k">{k}</span><span class="v">{v}</span></div>'
            for k, v in rows
        )
        st.markdown(f'<div class="values">{rows_html}</div>', unsafe_allow_html=True)

        with st.expander("Request and response (JSON)"):
            st.json({"request": payload, "response": result})

st.markdown(
    '<div class="note">Educational project. Not for real medical decisions.</div>',
    unsafe_allow_html=True,
)