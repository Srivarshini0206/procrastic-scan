import streamlit as st
from groq import Groq
import google.generativeai as genai
from dotenv import load_dotenv
import os
import ollama
# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="💻ProcrastiScan AI",
    page_icon="🧠",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

.block-container {
    max-width: 1100px;
}

.stButton > button {
    width: 100%;
    height: 55px;
    border-radius: 12px;
    font-size: 18px;
    font-weight: bold;
}

div[data-testid="stMetric"] {
    background-color: rgba(255,255,255,0.05);
    padding: 15px;
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.08);
}

</style>
""", unsafe_allow_html=True)

# ---------------- HERO BANNER ----------------

st.markdown("""
<div style='
text-align:center;
padding:25px;
background:linear-gradient(90deg,#6a11cb,#2575fc);
border-radius:15px;
margin-bottom:25px;'>

<h1 style='color:white;'>
💻 ProcrastiScan AI
</h1>

<p style='color:white;font-size:18px;'>
Discover your productivity patterns and unlock smarter work habits 🚀
</p>

</div>
""", unsafe_allow_html=True)

# ---------------- AI LOGO ----------------

st.image(
    "https://cdn-icons-png.flaticon.com/512/4712/4712109.png",
    width=90
)

# ---------------- AI SETUP ----------------

load_dotenv()

DEFAULT_GROQ_MODEL = "llama-3.1-8b-instant"
DEFAULT_OLLAMA_MODEL = "llama3.2:latest"
DEFAULT_GEMINI_MODEL = "gemini-1.5-flash"

AI_PROVIDERS = {
    "Local AI (Ollama)": {
        "description": "Runs on your machine through Ollama.",
        "default_model": DEFAULT_OLLAMA_MODEL,
    },
    "Groq BYOK": {
        "description": "Uses the Groq API with the user's own token.",
        "default_model": DEFAULT_GROQ_MODEL,
    },
    "Gemini BYOK": {
        "description": "Uses the Google Gemini API with the user's own token.",
        "default_model": DEFAULT_GEMINI_MODEL,
    },
}


def get_ollama_models():
    try:
        response = ollama.list()
    except Exception:
        return []

    if isinstance(response, dict):
        models = response.get("models", [])
    else:
        models = getattr(response, "models", [])

    names = []
    for model in models:
        if isinstance(model, dict):
            name = model.get("name") or model.get("model")
        else:
            name = getattr(model, "name", None) or getattr(model, "model", None)
        if name:
            names.append(name)
    return names


def build_prompt(task, deadline, difficulty):
    return f"""
You are ProcrastiScan AI.

Task: {task}
Deadline: {deadline}
Difficulty: {difficulty}

Provide:

1. Procrastination Personality Type
2. Risk Score (out of 100)
3. Urgency Level
4. A short humorous observation
5. Three practical action steps
6. A motivational quote

Keep it concise, helpful and fun.
"""


def get_ai_response(prompt, provider, model, api_key=None):
    if provider == "Local AI (Ollama)":
        try:
            response = ollama.chat(
                model=model,
                messages=[{"role": "user", "content": prompt}]
            )
            return response["message"]["content"]
        except Exception as exc:
            raise ValueError(
                f"Ollama could not run model '{model}'. "
                f"Choose an installed model from the sidebar or run: ollama pull {model}"
            ) from exc

    if provider == "Groq BYOK":
        token = api_key or os.getenv("GROQ_API_KEY")
        if not token:
            raise ValueError(
                "Add your Groq token in the sidebar or set GROQ_API_KEY in .env."
            )

        client = Groq(api_key=token)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content

    if provider == "Gemini BYOK":
        token = api_key or os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not token:
            raise ValueError(
                "Add your Gemini token in the sidebar or set GEMINI_API_KEY in .env."
            )

        genai.configure(api_key=token)
        model_client = genai.GenerativeModel(model)
        response = model_client.generate_content(prompt)
        return response.text

    raise ValueError(f"Unsupported AI provider: {provider}")


def render_ai_settings():
    st.subheader("AI Provider")
    provider = st.selectbox(
        "Choose inference mode",
        list(AI_PROVIDERS.keys()),
        help="Use Ollama for local inference or bring your own cloud AI token."
    )

    st.caption(AI_PROVIDERS[provider]["description"])

    if provider == "Local AI (Ollama)":
        installed_ollama_models = get_ollama_models()
        st.info("Runs locally through Ollama. Make sure Ollama is running.")
        if installed_ollama_models:
            default_index = (
                installed_ollama_models.index(DEFAULT_OLLAMA_MODEL)
                if DEFAULT_OLLAMA_MODEL in installed_ollama_models
                else 0
            )
            ai_model = st.selectbox(
                "Ollama model",
                installed_ollama_models,
                index=default_index
            )
        else:
            st.warning("No Ollama models found. Pull one with `ollama pull llama3.2`.")
            ai_model = st.text_input(
                "Ollama model",
                value=AI_PROVIDERS[provider]["default_model"]
            )
        api_key = None
    else:
        token_label = "Groq API token" if provider == "Groq BYOK" else "Gemini API token"
        model_label = "Groq model" if provider == "Groq BYOK" else "Gemini model"
        token_env = "GROQ_API_KEY" if provider == "Groq BYOK" else "GEMINI_API_KEY"

        st.info("BYOK: your token is used only for this session.")
        ai_model = st.text_input(
            model_label,
            value=AI_PROVIDERS[provider]["default_model"]
        )
        api_key = st.text_input(
            token_label,
            value="",
            type="password",
            placeholder=f"Optional if {token_env} is in .env"
        )

    return provider, ai_model, api_key


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("🧠 ProcrastiScan AI")

    st.write(
        "Find out why you're procrastinating and get a personalized action plan."
    )

    st.success("AI-powered with local inference and BYOK options")

    st.caption("Version 1.0")

    st.markdown("---")


    st.write("🧠 Behavioral Insights")
    st.write("📊 Productivity Insights")
    st.write("💡 Motivational Coaching")

# ---------------- MAIN CONTENT ----------------

st.markdown("### 🚀 AI-Powered Productivity Analyzer")

settings_left, settings_center, settings_right = st.columns([1, 2, 1])
with settings_center:
    provider, ai_model, api_key = render_ai_settings()

st.markdown("---")

st.info(
    "Enter a task and receive personalized productivity insights and action plans."
)

task = st.text_input("📌 What task are you avoiding?")
deadline = st.text_input("⏳ Deadline")

difficulty = st.selectbox(
    "⚡ Difficulty",
    ["Easy", "Medium", "Hard"]
)

# ---------------- DIFFICULTY INDICATOR ----------------

if difficulty == "Easy":
    st.success("😎 Easy Mission")

elif difficulty == "Medium":
    st.warning("🤔 Challenge Accepted")

else:
    st.error("💀 Boss Level Task")

# ---------------- ANALYSIS BUTTON ----------------

if st.button("🚀 Analyze My Productivity"):

    with st.spinner("Analyzing your productivity patterns..."):

        st.toast("🧠 AI is analyzing your productivity...")

        prompt = build_prompt(task, deadline, difficulty)

        try:
            ai_response = get_ai_response(
                prompt=prompt,
                provider=provider,
                model=ai_model,
                api_key=api_key
            )
        except Exception as exc:
            st.error(f"AI request failed: {exc}")
            st.stop()

    # ---------------- DASHBOARD METRICS ----------------

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="🤖 AI Confidence",
            value="95%"
        )

    with col2:
        st.metric(
            label="🧠 Analysis",
            value="Ready"
        )

    with col3:
        st.metric(
            label="⚡ Status",
            value="Active"
        )

    st.markdown("---")

    # ---------------- PRODUCTIVITY ASSESSMENT ----------------

    st.subheader("📊 Productivity Assessment")

    score = 85

    st.progress(score / 100)

    if score > 70:
        st.error("🔴 High Improvement Opportunity")

    elif score > 40:
        st.warning("🟡 Moderate Improvement Opportunity")

    else:
        st.success("🟢 Strong Productivity Habits")

    st.markdown("---")

    # ---------------- AI INSIGHTS ----------------

    st.subheader("🧠 AI Insights")

    st.write(ai_response)

    st.markdown("---")

    st.success(
        "💡 Remember: Starting badly is better than not starting at all."
    )

# ---------------- FOOTER ----------------

st.markdown("---")

st.markdown(
    """
    <div style="
        text-align:center;
        font-size:11px;
        color:gray;
        margin-top:20px;">
        Built by Bharath & Varshini
    </div>
    """,
    unsafe_allow_html=True
)
