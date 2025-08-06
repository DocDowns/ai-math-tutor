import streamlit as st
import openai

# ---- CONFIG ----
openai.api_key = st.secrets["OPENAI_API_KEY"]

st.set_page_config(page_title="AI Math Tutor", page_icon="📘")

# ---- SESSION STATE INIT ----
if "history" not in st.session_state:
    st.session_state.history = []
if "topic_index" not in st.session_state:
    st.session_state.topic_index = 0
if "onboarded" not in st.session_state:
    st.session_state.onboarded = False

# ---- COURSE TOPICS ----
topics = [
    "Percentages and Percent Change",
    "Proportional Reasoning",
    "Measurement Systems and Unit Conversion",
    "Linear vs. Exponential Growth",
    "Probability and Conditional Reasoning",
    "Visual Data (Charts, Graphs)",
    "Descriptive Statistics",
    "Financial Literacy: Interest, Loans, Credit"
]

# ---- ONBOARDING ----
def run_onboarding():
    st.title("📘 Welcome to Your AI Math 123 Tutor")
    st.write("Let’s customize your experience.")

    style = st.radio("How do you prefer to learn?", ["Short explanations", "Step-by-step breakdowns", "Ask me questions"])
    focus = st.radio("What’s your biggest concern?", ["Understanding concepts", "Keeping up with work", "Test performance"])
    memory = st.radio("Should I remember your progress today?", ["Yes", "No"])

    if st.button("Start Tutoring"):
        st.session_state.onboarded = True
        st.session_state.learning_style = style
        st.session_state.learning_focus = focus
        st.session_state.remember = memory == "Yes"

# ---- AI TUTOR ----
def generate_response(user_input, topic):
    messages = [
        {"role": "system", "content": f"You are a helpful math tutor for a community college course called Math 123 (Quantitative Reasoning). The student prefers '{st.session_state.learning_style}' explanations and is most concerned about '{st.session_state.learning_focus}'. Focus on today's topic: '{topic}'."},
        {"role": "user", "content": user_input}
    ]
    if st.session_state.remember:
        for entry in st.session_state.history[-5:]:
            messages.insert(1, {"role": "user", "content": entry["user"]})
            messages.insert(2, {"role": "assistant", "content": entry["assistant"]})
    response = openai.ChatCompletion.create(model="gpt-4o", messages=messages)
    return response.choices[0].message.content.strip()

# ---- MAIN TUTOR UI ----
def run_tutor():
    st.title("📘 Math 123 AI Tutor")
    topic = topics[st.session_state.topic_index]
    st.subheader(f"Current Topic: {topic}")

    user_input = st.text_input("Ask a question or type 'next' to move on:")

    if user_input:
        if user_input.lower().strip() == "next":
            st.session_state.topic_index = min(st.session_state.topic_index + 1, len(topics) - 1)
            st.experimental_rerun()
        else:
            reply = generate_response(user_input, topic)
            st.session_state.history.append({"user": user_input, "assistant": reply})
            st.markdown(f"**Tutor:** {reply}")

    if st.session_state.remember and st.session_state.history:
        with st.expander("💬 Session History"):
            for turn in st.session_state.history[-5:]:
                st.markdown(f"**You:** {turn['user']}")
                st.markdown(f"**Tutor:** {turn['assistant']}")

# ---- RUN APP ----
if not st.session_state.onboarded:
    run_onboarding()
else:
    run_tutor()
