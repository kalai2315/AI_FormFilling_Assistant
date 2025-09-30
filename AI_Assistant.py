import streamlit as st
from streamlit_mic_recorder import mic_recorder
from groq import Groq
import google.generativeai as genai
import os
from dotenv import load_dotenv
import time
import pandas as pd
import json
import re

# ---- Load ENV ----
load_dotenv()
GROQ_API_KEY = os.getenv("groq_api_key")
GEMINI_API_KEY = os.getenv("Gemini_API_KEY")

client = Groq(api_key=GROQ_API_KEY)
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

# ---- Form Fields ----
fields = [
    "Patient Name",
    "Age/Date of Birth",
    "Gender",
    "Contact Number",
    "Reason for Visit / Symptoms",
    "Speciality",
    "Doctor Name",
    "Date and Time"
]

# ---- Field-specific prompts ----
field_prompts = {
    "Patient Name": "Extract only the patient's full name. Return only the name.",
    "Age/Date of Birth": "Extract age or date of birth. Normalize to DD-MM-YYYY format. Return only the value.",
    "Gender": "Extract gender. Return 'Male', 'Female', or 'Other'.",
    "Contact Number": "Extract the phone number. Return only digits or formatted number.",
    "Reason for Visit / Symptoms": "Extract main reason for visit or symptoms. Return only relevant phrase.",
    "Speciality": "Extract medical speciality. Normalize casual terms (e.g., 'eye doctor' → 'Ophthalmologist').",
    "Doctor Name": "Extract doctor's name. Return only the name.",
    "Date and Time": "Extract appointment date and time. Normalize to 'DD-MM-YYYY HH:MM'."
}

# ---- Session State ----
if "form" not in st.session_state:
    st.session_state.form = {field: "" for field in fields}
if "recorded_audio" not in st.session_state:
    st.session_state.recorded_audio = None
if "processed" not in st.session_state:
    st.session_state.processed = False
if "play_video" not in st.session_state:
    st.session_state.play_video = False

# ---- Streamlit Layout ----
st.set_page_config(page_title="📝 Voice Form", layout="wide")
st.title("Healthcare Assistant")

col1, col2 = st.columns([1, 2])

# --- Avatar + Recorder + Button ---
with col1:
    st.markdown(
        """
        <style>
        video {
            width: 100% !important;
            max-width: 250px;
            height: auto !important;
            border-radius: 12px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    # Display video
    if st.session_state.play_video:
        st.markdown(
            """
            <video autoplay muted loop playsinline width="250" style="border-radius:12px;">
                <source src="assistant.mp4" type="video/mp4">
            </video>
            """,
            unsafe_allow_html=True
        )
    else:
        st.video("assistant.mp4")

    # Mic recorder
    audio = mic_recorder(
        start_prompt="Speak Now",
        stop_prompt="Finish Recording",
        key="freeflow_recorder",
        just_once=True
    )

    if audio:
        st.session_state.recorded_audio = audio["bytes"]
        st.session_state.processed = False
        st.session_state.play_video = True
        st.success("Recording saved!")

    # Fill form button
    if st.button("Fill Form") and st.session_state.recorded_audio and not st.session_state.processed:
        start_time = time.time()
        temp_filename = f"temp_{int(time.time())}.wav"
        with open(temp_filename, "wb") as f:
            f.write(st.session_state.recorded_audio)

        with st.spinner("Processing your form, please wait..."):
            try:
                # Transcribe audio
                with open(temp_filename, "rb") as f:
                    transcription = client.audio.transcriptions.create(
                        file=f,
                        model="whisper-large-v3",
                        language="en"
                    )
                text = transcription.text.strip()

                # Create prompt for LLM
                fields_prompt_text = "\n".join([f"{field}: {field_prompts[field]}" for field in fields])
                prompt = (
                    f"You are a medical form assistant. Extract all required fields from the text below. "
                    f"Return ONLY valid JSON. Keys must exactly match: {', '.join(fields)}\n\n"
                    f"{fields_prompt_text}\n\nText:\n'{text}'"
                )

                response = model.generate_content(prompt)
                result_text = response.text.strip()

                # Extract JSON safely
                json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
                if json_match:
                    try:
                        form_data = json.loads(json_match.group())
                    except json.JSONDecodeError:
                        form_data = {field: "" for field in fields}
                        st.warning("LLM returned invalid JSON. Empty form used.")
                else:
                    form_data = {field: "" for field in fields}
                    st.warning("No JSON found in LLM output. Empty form used.")

                # Update session state
                for field in fields:
                    st.session_state.form[field] = form_data.get(field, "")

                st.session_state.processed = True
                st.success(f"Form auto-filled in {time.time() - start_time:.2f} seconds!")
            except Exception as e:
                st.error(f"Error during form extraction: {e}")

# --- Form Fields ---
with col2:
    st.subheader("Form Fields")
    for field in fields:
        st.text_input(field, value=st.session_state.form[field], key=f"input_{field}")

    # --- Export CSV ---
    if st.session_state.processed:
        df = pd.DataFrame([st.session_state.form])
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Confirm and Download",
            data=csv,
            file_name="voice_form.csv",
            mime="text/csv"
        )
