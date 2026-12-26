import base64
from pathlib import Path
import re
import streamlit as st

st.set_page_config(
    page_title="Healthcare Assistant - Capstone Project - Winter School MUJ",
    layout="wide",
)

DOCS_DIR = Path("data/trusted_docs")

# Keep question retrieval inside the document set for the selected widget.
CONDITION_DOC_HINTS = {
    "Thyroid": ("thyroid",),
    "PCOS": ("pcos",),
    "Diabetes": ("diabetes", "blood_sugar"),
    "High BP": ("blood_pressure", "hypertension"),
    "IBS": ("ibs",),
    "Dengue": ("dengue",),
    "Dehydration": ("dehydration", "hydration"),
    "Chicken Pox": ("chicken_pox", "chickenpox", "varicella"),
    "Toothache": ("toothache", "dental"),
    "Fever": ("fever",),
}

CONDITIONS = {
    "Thyroid": {
        "code": "THY",
        "tag": "ENDOCRINE * T3 / T4 / TSH",
        "title": "Thyroid Health",
        "summary": "The thyroid gland regulates metabolism, energy, temperature, and heart rate.",
        "material": "Underactive (hypothyroid) vs overactive (hyperthyroid) states need lab tests (TSH, Free T4). Never self-adjust hormone doses.",
        "symptoms": "Fatigue, weight shifts, cold/heat intolerance, dry skin, palpitations, mood changes.",
        "red_flags": "Severe chest pain, rapid irregular heartbeat, neck swelling causing breathing trouble.",
        "prompt": "What are common signs and lab tests for thyroid imbalance?",
        "accent": "#1d4ed8",
        "bg_svg": "#dbeafe",
        "accent_hex": "1d4ed8",
    },
    "PCOS": {
        "code": "PCOS",
        "tag": "HORMONAL * CYCLE & INSULIN",
        "title": "PCOS Overview",
        "summary": "Polycystic ovary syndrome involves irregular ovulation, androgen effects, and insulin resistance.",
        "material": "Cycle tracking, balanced nutrition, strength/cardio activity, and gynecological evaluation help manage long-term risks.",
        "symptoms": "Irregular periods, acne, excess facial/body hair, pelvic discomfort, insulin resistance.",
        "red_flags": "Severe unilateral pelvic pain, fainting, very heavy uncontrolled bleeding.",
        "prompt": "What are common signs and management basics for PCOS?",
        "accent": "#2563eb",
        "bg_svg": "#eff6ff",
        "accent_hex": "2563eb",
    },
    "Diabetes": {
        "code": "GLC",
        "tag": "METABOLIC * BLOOD GLUCOSE",
        "title": "Diabetes & Glucose",
        "summary": "Elevated blood glucose caused by reduced insulin secretion or impaired insulin sensitivity.",
        "material": "Fiber-rich meals, regular walking, glucose monitoring, and HbA1c follow-ups keep levels steadier.",
        "symptoms": "Increased thirst, frequent urination, fatigue, blurred vision, slow-healing cuts.",
        "red_flags": "Vomiting, fruity breath, rapid breathing, confusion, very high glucose readings.",
        "prompt": "What are common signs of high blood sugar?",
        "accent": "#0284c7",
        "bg_svg": "#e0f2fe",
        "accent_hex": "0284c7",
    },
    "High BP": {
        "code": "BP",
        "tag": "CARDIOVASCULAR * MMHG",
        "title": "High Blood Pressure",
        "summary": "Persistently elevated pressure exerted by circulating blood against artery walls.",
        "material": "Lower sodium intake, consistent movement, sleep hygiene, and seated cuff checks over multiple days.",
        "symptoms": "Often asymptomatic; occasionally morning headaches, dizziness, or blurred vision.",
        "red_flags": "Chest pain, shortness of breath, numbness/weakness, sudden vision loss.",
        "prompt": "How is high blood pressure monitored and reduced?",
        "accent": "#1e40af",
        "bg_svg": "#dbeafe",
        "accent_hex": "1e40af",
    },
    "IBS": {
        "code": "IBS",
        "tag": "GASTROINTESTINAL * GUT-BRAIN",
        "title": "Irritable Bowel Syndrome (IBS)",
        "summary": "A functional gut disorder causing recurring abdominal discomfort and altered bowel habits.",
        "material": "Food/symptom diaries, gradual soluble fiber, stress management, and ruling out celiac/IBD with a clinician.",
        "symptoms": "Cramping, bloating, gas, alternating constipation and diarrhea.",
        "red_flags": "Unexplained weight loss, blood in stool, anemia, waking from sleep with pain.",
        "prompt": "What are common triggers and relief steps for IBS?",
        "accent": "#0369a1",
        "bg_svg": "#e0f2fe",
        "accent_hex": "0369a1",
    },
    "Dengue": {
        "code": "DEN",
        "tag": "VECTOR-BORNE * PLATELETS",
        "title": "Dengue Fever",
        "summary": "Mosquito-borne viral illness that can lower platelet counts and cause fluid leakage.",
        "material": "Prioritize oral fluids, rest, and doctor-guided CBC/platelet monitoring. Avoid NSAIDs/aspirin unless advised.",
        "symptoms": "High fever, severe headache, retro-orbital pain, body/joint aches, rash.",
        "red_flags": "Severe abdominal pain, persistent vomiting, bleeding gums/nose, cold clammy skin.",
        "prompt": "What are warning signs and hydration care for dengue?",
        "accent": "#1d4ed8",
        "bg_svg": "#dbeafe",
        "accent_hex": "1d4ed8",
    },
    "Dehydration": {
        "code": "H2O",
        "tag": "FLUIDS * ELECTROLYTES",
        "title": "Dehydration",
        "summary": "Occurs when fluid loss exceeds intake, impairing circulation and temperature control.",
        "material": "Use ORS or electrolyte-balanced fluids in small frequent sips rather than chugging plain water during vomiting/diarrhea.",
        "symptoms": "Thirst, dry mouth, dark urine, dizziness, lightheadedness, tiredness.",
        "red_flags": "Inability to keep fluids down, confusion, sunken eyes, very low urine output.",
        "prompt": "How do you rehydrate safely after dehydration?",
        "accent": "#0284c7",
        "bg_svg": "#e0f2fe",
        "accent_hex": "0284c7",
    },
    "Chicken Pox": {
        "code": "VZV",
        "tag": "VIRAL * VARICELLA RASH",
        "title": "Chicken Pox",
        "summary": "Contagious varicella-zoster viral infection causing itchy fluid-filled blisters.",
        "material": "Isolation until lesions crust over, calamine/cool compresses for itch, trimmed nails to prevent secondary infection.",
        "symptoms": "Low-grade fever, tiredness, itchy spots progressing to vesicles and crusts.",
        "red_flags": "Pus/spreading redness around sores, persistent high fever, trouble breathing, stiff neck.",
        "prompt": "How is chicken pox cared for and prevented from spreading?",
        "accent": "#2563eb",
        "bg_svg": "#eff6ff",
        "accent_hex": "2563eb",
    },
    "Toothache": {
        "code": "DEN-T",
        "tag": "DENTAL * ORAL CARE",
        "title": "Toothache",
        "summary": "Dental pain from cavities, enamel wear, gum inflammation, cracked fillings, or abscesses.",
        "material": "Warm salt-water rinses, gentle flossing to clear debris, and timely dentist evaluation; do not place aspirin on gums.",
        "symptoms": "Throbbing pain, hot/cold sensitivity, gum swelling, pain while biting.",
        "red_flags": "Facial/jaw swelling, fever, pus discharge, difficulty swallowing or opening mouth.",
        "prompt": "What temporary care helps a toothache before seeing a dentist?",
        "accent": "#1e3a8a",
        "bg_svg": "#dbeafe",
        "accent_hex": "1e3a8a",
    },
    "Fever": {
        "code": "TMP",
        "tag": "SYSTEMIC * IMMUNE RESPONSE",
        "title": "Fever",
        "summary": "A temporary rise in body temperature, most commonly signaling an infection or inflammation.",
        "material": "Light clothing, rest, hydration, and weight/label-guided antipyretics if uncomfortable; track duration and pattern.",
        "symptoms": "Warmth, chills, sweating, body aches, mild headache, reduced appetite.",
        "red_flags": "Very high fever, rash, stiff neck, confusion, seizures, lasting >3 days.",
        "prompt": "When should a fever be evaluated by a doctor?",
        "accent": "#1d4ed8",
        "bg_svg": "#eff6ff",
        "accent_hex": "1d4ed8",
    },
}


def load_docs() -> list[tuple[str, str]]:
    if not DOCS_DIR.exists():
        return []
    docs = []
    for p in sorted(DOCS_DIR.glob("*.txt")):
        docs.append((p.name, p.read_text(encoding="utf-8", errors="replace")))
    return docs


STOPWORDS = {
    "about", "after", "and", "are", "can", "does", "for", "from", "how",
    "is", "it", "of", "the", "this", "to", "what", "when", "with", "you",
}


def tokenize(text: str) -> set[str]:
    return {
        word
        for word in re.findall(r"[a-z0-9]+", text.lower())
        if len(word) > 2 and word not in STOPWORDS
    }


def retrieve(
    query: str,
    docs: list[tuple[str, str]],
    condition: str,
) -> list[tuple[int, str, str]]:
    q_tokens = tokenize(query)
    if not q_tokens:
        return []
    hints = CONDITION_DOC_HINTS.get(condition, ())
    scoped_docs = [
        (name, content)
        for name, content in docs
        if any(hint in Path(name).stem.lower() for hint in hints)
    ]
    if not scoped_docs:
        return []
    scored = []
    for name, content in scoped_docs:
        paras = [para.strip() for para in re.split(r"\n\s*\n", content) if para.strip()]
        sections = []
        heading = ""
        for para in paras:
            if para.lower().startswith("source:"):
                continue
            if len(para.split()) <= 10 and not re.search(r"[.!?]$", para):
                heading = para
                continue
            sections.append(f"{heading}\n{para}" if heading else para)
            heading = ""
        for section in sections:
            p_tokens = tokenize(section)
            score = len(q_tokens & p_tokens)
            if score > 0:
                scored.append((score, name, section))
    scored.sort(key=lambda x: x[0], reverse=True)
    if not scored:
        return []
    top_score = scored[0][0]
    if top_score < 1:
        return []
    filtered = [item for item in scored if item[0] >= max(1, int(top_score * 0.7))]
    return (filtered or scored[:1])[:2]


def answer_as_bullets(retrieved: list[tuple[int, str, str]]) -> str:
    """Format retrieved local passages as a short heading and readable bullet points."""
    formatted = []
    for _, _, section in retrieved:
        title, separator, body = section.partition("\n")
        if separator:
            formatted.append(f"**{title}**")
        else:
            body = title
        sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", body) if part.strip()]
        formatted.extend(f"- {sentence}" for sentence in sentences)
    return "\n\n".join(formatted)


def answer_is_supported(answer: str, retrieved: list[tuple[int, str, str]]) -> bool:
    if not retrieved:
        return False
    source_tokens = set()
    for _, _, para in retrieved:
        source_tokens |= tokenize(para)
    ans_tokens = tokenize(answer)
    if not ans_tokens:
        return False
    overlap = len(ans_tokens & source_tokens) / max(1, len(ans_tokens))
    return overlap >= 0.35


def select_condition(condition: str) -> None:
    """Update the selected topic before Streamlit recreates the question widget."""
    st.session_state.selected_condition = condition
    st.session_state.question_text = ""


def cycle_condition(direction: int) -> None:
    """Move to the previous or next topic and clear the old question."""
    names = list(CONDITIONS)
    current = names.index(st.session_state.selected_condition)
    st.session_state.selected_condition = names[(current + direction) % len(names)]
    st.session_state.question_text = ""


def ask_sample_question(question: str) -> None:
    """Fill the single question bar from a one-click example."""
    st.session_state.question_text = question


def condition_visual_html(topic: str) -> str:
    slug = topic.strip().lower().replace("-", "_").replace(" ", "_")
    candidates = [slug]
    if slug == "chickenpox":
        candidates.append("chicken_pox")
    elif slug == "chicken_pox":
        candidates.append("chickenpox")

    img_dir = Path("assets/conditions")
    for stem in candidates:
        for ext, mime in [
            (".jpg", "image/jpeg"),
            (".jpeg", "image/jpeg"),
            (".png", "image/png"),
            (".webp", "image/webp"),
        ]:
            fp = img_dir / f"{stem}{ext}"
            if fp.exists():
                b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
                return (
                    f'<div class="hc-visual-card">'
                    f'<img src="data:{mime};base64,{b64}" alt="{topic}" class="hc-visual-img" />'
                    f'</div>'
                )
        svg_fp = img_dir / f"{stem}.svg"
        if svg_fp.exists():
            return (
                f'<div class="hc-visual-card">'
                f'{svg_fp.read_text(encoding="utf-8")}'
                f'</div>'
            )

    return (
        f'<div class="hc-visual-card hc-visual-fallback">'
        f'<span>{topic}</span>'
        f'</div>'
    )
if "selected_condition" not in st.session_state:
    st.session_state.selected_condition = "Thyroid"
if "question_text" not in st.session_state:
    st.session_state.question_text = ""

st.markdown(
    """
    <div class="hero-banner">
      <div class="hero-eyebrow">HEALTHCARE INFORMATION ASSISTANT · WINTER SCHOOL MUJ</div>
      <div class="hero-title">Clear health information, all in one place.</div>
      <div class="hero-sub">Explore a topic, review trusted study notes, and ask a question grounded in local documents.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

question = st.text_input(
    "Ask a question or search a topic",
    key="question_text",
    placeholder="Try: PCOS symptoms, how to rehydrate, or fever in children...",
)
QUERY_ALIASES = {
    "Thyroid": ("thyroid", "hypothyroid", "hyperthyroid"),
    "PCOS": ("pcos", "polycystic ovary", "p.m.o.s."),
    "Diabetes": ("diabetes", "blood sugar", "glucose"),
    "High BP": ("high bp", "blood pressure", "hypertension", "bp"),
    "IBS": ("ibs", "irritable bowel", "bowel syndrome"),
    "Dengue": ("dengue",),
    "Dehydration": ("dehydration", "rehydrate", "hydration"),
    "Chicken Pox": ("chicken pox", "chickenpox", "varicella"),
    "Toothache": ("toothache", "tooth pain", "dental pain"),
    "Fever": ("fever", "high temperature"),
}
query_lower = question.strip().lower()
for condition, aliases in QUERY_ALIASES.items():
    if any(alias in query_lower for alias in aliases):
        st.session_state.selected_condition = condition
        break
active_name = st.session_state.selected_condition
if question.strip():
    st.markdown('<div class="section-heading">Answer <span>Retrieved from the selected topic’s local trusted documents.</span></div>', unsafe_allow_html=True)
    with st.container(border=True):
        docs = load_docs()
        retrieved = retrieve(question, docs, active_name)
        if retrieved:
            combined = "\n\n".join(para for _, _, para in retrieved)
            supported = answer_is_supported(combined, retrieved)
            status = "Grounded in local documents" if supported else "Partial lexical match (verify manually)"
            st.success(f"Verifier: {status}")
            st.markdown(answer_as_bullets(retrieved))
            with st.expander("View retrieved sources"):
                for score, fname, para in retrieved:
                    st.markdown(f"**{fname}** · relevance {score}")
                    st.write(para)
        else:
            st.warning("No sufficiently relevant passage found in the trusted local documents for this topic.")

sample_questions = (
    "Does eating sweets increase BP?",
    "What are common PCOS symptoms?",
    "How can I rehydrate safely?",
    "When is a fever urgent?",
    "What are common thyroid symptoms?",
    "What tests check thyroid function?",
    "What symptoms can diabetes cause?",
    "What does high blood pressure usually feel like?",
    "What can cause IBS symptoms?",
    "How can I avoid dengue mosquito bites?",
    "How does chickenpox spread?",
    "What can cause a toothache?",
)
with st.expander("Try one of 12 sample questions"):
    for row_start in range(0, len(sample_questions), 3):
        sample_cols = st.columns(3)
        for column_index, sample in enumerate(sample_questions[row_start : row_start + 3]):
            question_index = row_start + column_index
            sample_cols[column_index].button(
                sample,
                key=f"sample_question_{question_index}",
                use_container_width=True,
                on_click=ask_sample_question,
                args=(sample,),
            )
heading_col, previous_col, next_col = st.columns([6, 1.4, 1.2])
with heading_col:
    st.markdown('<div class="section-heading">Explore a health topic <span>All topics stay visible while you ask a question.</span></div>', unsafe_allow_html=True)
with previous_col:
    st.button("← Previous", key="previous_topic", use_container_width=True, on_click=cycle_condition, args=(-1,))
with next_col:
    st.button("Next →", key="next_topic", use_container_width=True, on_click=cycle_condition, args=(1,))

names = list(CONDITIONS)
for row_start in range(0, len(names), 5):
    row_names = names[row_start : row_start + 5]
    cols = st.columns(5, gap="medium")
    for idx, name in enumerate(row_names):
        active = st.session_state.selected_condition == name
        label = f"{'* ' if active else ''}{name}"
        cols[idx].button(
            label,
            key=f"widget_{name}",
            use_container_width=True,
            type="primary" if active else "secondary",
            on_click=select_condition,
            args=(name,),
        )

active_name = st.session_state.selected_condition
info = CONDITIONS[active_name]

left_col, right_col = st.columns([1.05, 1.95], gap="large")
with left_col:
    with st.container(border=True):
        st.markdown(condition_visual_html(active_name), unsafe_allow_html=True)
        st.markdown(f"**Topic:** {active_name}")
        st.caption(info["tag"])

with right_col:
    with st.container(border=True):
        st.markdown(f"## {info['title']}")
        st.markdown(f"**Overview**  \n{info['summary']}")
        st.markdown(f"**Key material**  \n{info['material']}")
        st.markdown(f"**Common symptoms**  \n{info['symptoms']}")
        st.markdown(f"**When to seek care**  \n{info['red_flags']}")

st.caption("Medical disclaimer · Educational information only; not a substitute for professional medical advice.")

# APP_THEME
st.markdown("""
<style>
:root { --page:#f4faf6; --ink:#17332a; --muted:#60766b; --green:#176b4d; --soft:#eaf5ee; --line:#dce9e0; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], .main { background:radial-gradient(ellipse at top left,#eaf5ee 0%,var(--page) 44%,#f8fbf9 100%) !important; color:var(--ink) !important; }
[data-testid="stHeader"], [data-testid="stToolbar"] { background:transparent !important; }
.block-container { max-width:1320px !important; padding-top:2.2rem !important; padding-bottom:2.5rem !important; }
html, body, [class*="css"], .stApp { font-family:"Segoe UI",Arial,sans-serif !important; color:var(--ink) !important; }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { color:var(--ink) !important; font-size:1.02rem !important; font-weight:550 !important; line-height:1.7 !important; }
h1,h2,h3 { color:var(--ink) !important; font-weight:750 !important; letter-spacing:-.025em !important; }
h2 { font-size:1.8rem !important; }
.hero-banner { background:linear-gradient(120deg,#174f3c,#267454) !important; color:white !important; padding:2rem 2.2rem !important; border-radius:24px !important; margin:0 0 2rem !important; box-shadow:0 14px 34px rgba(23,79,60,.16) !important; }
.hero-banner * { color:white !important; }
.hero-eyebrow { font-size:.78rem !important; font-weight:750 !important; letter-spacing:.12em !important; opacity:.82 !important; margin-bottom:.65rem !important; }
.hero-title { font-size:clamp(1.8rem,3vw,2.65rem) !important; line-height:1.15 !important; font-weight:800 !important; letter-spacing:-.04em !important; }
.hero-sub { font-size:1.05rem !important; margin-top:.8rem !important; opacity:.9 !important; line-height:1.55 !important; }
.section-heading { color:var(--ink) !important; font-size:1.35rem !important; font-weight:750 !important; margin:1.4rem 0 .9rem !important; }
.section-heading span { display:block !important; color:var(--muted) !important; font-size:.94rem !important; font-weight:500 !important; margin-top:.25rem !important; }
[data-testid="stVerticalBlockBorderWrapper"] { background:rgba(255,255,255,.9) !important; border:1px solid var(--line) !important; border-radius:18px !important; box-shadow:0 5px 18px rgba(28,64,46,.045) !important; }
div.stButton > button { min-height:3.35rem !important; border-radius:13px !important; border:1px solid #d6e7dc !important; background:#fff !important; color:var(--ink) !important; font-size:1.02rem !important; font-weight:700 !important; box-shadow:0 3px 10px rgba(28,64,46,.04) !important; transition:transform .15s ease,box-shadow .15s ease,background .15s ease !important; }
div.stButton > button:hover { transform:translateY(-2px) !important; border-color:#8ab9a0 !important; background:var(--soft) !important; color:var(--green) !important; box-shadow:0 7px 16px rgba(28,64,46,.1) !important; }
div.stButton > button[kind="primary"] { background:var(--green) !important; border-color:var(--green) !important; color:#fff !important; box-shadow:0 6px 16px rgba(23,107,77,.2) !important; }
div.stButton > button[kind="primary"] p,div.stButton > button[kind="primary"] span { color:#fff !important; }
div.stButton > button p,div.stButton > button span { font-weight:700 !important; }
[data-testid="stTextInput"] input { min-height:3rem !important; border-radius:12px !important; border:1px solid #cbded1 !important; background:#fff !important; color:var(--ink) !important; font-size:1.03rem !important; font-weight:550 !important; }
[data-testid="stTextInput"] input:focus { border-color:var(--green) !important; box-shadow:0 0 0 3px rgba(23,107,77,.12) !important; }
[data-testid="stAlert"] { border-radius:13px !important; }
.hc-visual-card { overflow:hidden !important; background:#f6faf7 !important; border:1px solid var(--line) !important; border-radius:15px !important; padding:10px !important; }
.hc-visual-img { display:block !important; width:100% !important; max-height:390px !important; object-fit:contain !important; border-radius:10px !important; }
[data-testid="stCaptionContainer"] { color:var(--muted) !important; }
@media (max-width:700px) { .block-container { padding-top:1.2rem !important; } .hero-banner { padding:1.5rem !important; border-radius:18px !important; } }
</style>
""", unsafe_allow_html=True)
