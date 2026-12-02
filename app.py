
import streamlit as st
import requests
import os
from openai import OpenAI

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="SAAD AI Voice Assistant",
    page_icon="🎙️",
    layout="centered"
)

st.title("🎙️ SAAD AI")
st.subheader("Your Personal AI Voice Assistant")

st.write(
    "Talk with your AI assistant using your voice. "
    "Ask anything about studies, trading, technology or daily life."
)

# ---------------- API CONFIG ----------------

API_KEY = st.secrets.get(
    "XAI_API_KEY",
    os.getenv("XAI_API_KEY", "")
)

if not API_KEY:
    st.warning(
        "Please add your XAI_API_KEY in Streamlit Secrets."
    )
    st.stop()

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.x.ai/v1"
)

STT_URL = "https://api.x.ai/v1/stt"
TTS_URL = "https://api.x.ai/v1/tts"

MODEL = "grok-4.7"

# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_audio" not in st.session_state:
    st.session_state.last_audio = None

# ---------------- SETTINGS ----------------

st.sidebar.title("⚙️ Settings")

language = st.sidebar.selectbox(
    "Voice Output Language",
    [
        "English",
        "Urdu",
        "Hindi",
        "Arabic",
        "French",
        "Spanish",
        "German"
    ]
)

language_codes = {
    "English": "en",
    "Urdu": "ur",
    "Hindi": "hi",
    "Arabic": "ar",
    "French": "fr",
    "Spanish": "es",
    "German": "de"
}

voice = st.sidebar.selectbox(
    "AI Voice",
    ["eve", "ara", "rex", "sal", "leo"]
)

topic = st.sidebar.selectbox(
    "Conversation Mode",
    [
        "General Assistant",
        "Study Assistant",
        "Forex Trading Assistant",
        "Technology Assistant",
        "Social Conversation"
    ]
)

if st.sidebar.button("🗑️ Clear Conversation"):
    st.session_state.messages = []
    st.session_state.last_audio = None
    st.rerun()

# ---------------- SYSTEM PROMPT ----------------

system_prompt = f"""
You are SAAD AI, a friendly and intelligent personal voice assistant.

Your conversation mode is: {topic}.

Instructions:
1. Talk naturally like a human assistant.
2. Understand Urdu, English, Hindi and other languages.
3. Reply in the same language the user uses.
4. Keep answers clear and conversational.
5. Help with studies, forex education, technology and daily life.
6. For trading, explain risks and never guarantee profits.
7. Avoid unnecessarily long answers.
8. Your output will be converted into speech.
"""

# ---------------- SPEECH TO TEXT ----------------

def transcribe_audio(audio_file):

    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }

    files = {
        "file": (
            "recording.wav",
            audio_file.getvalue(),
            "audio/wav"
        )
    }

    data = {
        "model": "grok-voice-transcribe-2.0"
    }

    response = requests.post(
        STT_URL,
        headers=headers,
        files=files,
        data=data,
        timeout=180
    )

    response.raise_for_status()

    return response.json()["text"]


# ---------------- GROK AI RESPONSE ----------------

def generate_response(user_text):

    conversation = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    conversation.extend(
        st.session_state.messages[-12:]
    )

    conversation.append({
        "role": "user",
        "content": user_text
    })

    response = client.responses.create(
        model=MODEL,
        input=conversation,
        store=False
    )

    return response.output_text


# ---------------- TEXT TO SPEECH ----------------

def generate_voice(text):

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "text": text,
        "voice_id": voice,
        "language": language_codes[language]
    }

    response = requests.post(
        TTS_URL,
        headers=headers,
        json=payload,
        timeout=180
    )

    response.raise_for_status()

    return response.content


# ---------------- DISPLAY CHAT ----------------

st.markdown("---")
st.subheader("💬 Conversation")

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])

# ---------------- VOICE INPUT ----------------

st.markdown("---")
st.subheader("🎤 Talk with SAAD AI")

audio_input = st.audio_input(
    "Record your voice"
)

if st.button(
    "🚀 Send Voice Message",
    use_container_width=True
):

    if audio_input is None:
        st.warning("Please record your voice first.")

    else:

        try:

            with st.spinner("Listening to your voice..."):

                user_text = transcribe_audio(
                    audio_input
                )

            if not user_text.strip():
                st.warning("No speech detected. Please try again.")
                st.stop()

            st.success("Voice successfully converted into text!")

            st.write("**You said:**")
            st.write(user_text)

            with st.spinner("SAAD AI is thinking..."):

                ai_reply = generate_response(
                    user_text
                )

            st.session_state.messages.append({
                "role": "user",
                "content": user_text
            })

            st.session_state.messages.append({
                "role": "assistant",
                "content": ai_reply
            })

            st.write("### 🤖 SAAD AI Reply")
            st.write(ai_reply)

            with st.spinner("Generating AI voice..."):

                audio_bytes = generate_voice(
                    ai_reply
                )

            st.session_state.last_audio = audio_bytes

            st.success("AI voice generated successfully!")

            st.audio(
                audio_bytes,
                format="audio/mpeg",
                autoplay=True
            )

        except requests.exceptions.RequestException as e:

            st.error(f"Grok Voice API Error: {e}")

        except Exception as e:

            st.error(f"Something went wrong: {e}")

# ---------------- TEXT CHAT FALLBACK ----------------

st.markdown("---")
st.subheader("⌨️ Or type your message")

typed_message = st.chat_input(
    "Write something to SAAD AI..."
)

if typed_message:

    try:

        with st.spinner("SAAD AI is thinking..."):

            ai_reply = generate_response(
                typed_message
            )

        st.session_state.messages.append({
            "role": "user",
            "content": typed_message
        })

        st.session_state.messages.append({
            "role": "assistant",
            "content": ai_reply
        })

        with st.spinner("Generating voice..."):

            audio_bytes = generate_voice(
                ai_reply
            )

        st.session_state.last_audio = audio_bytes

        st.rerun()

    except Exception as e:

        st.error(f"Error: {e}")

# ---------------- FOOTER ----------------

st.markdown("---")

st.caption(
    "SAAD AI | Powered by Grok API | Built with Streamlit"
)
