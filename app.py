import io
import time

import speech_recognition as sr
import streamlit as st

# Configuration for available APIs and languages
API_OPTIONS = {
    "Google Speech Recognition": "google",
    "Sphinx (Offline)": "sphinx"
}

# Mapping common language names to BCP-47 codes for Google
LANGUAGE_CODES = {
    "English (US)": "en-US",
    "Spanish": "es-ES",
    "French": "fr-FR",
    "German": "de-DE",
    "Chinese (Mandarin)": "zh-CN",
    "Russian": "ru-RU"
}
DEFAULT_LANGUAGE = "English (US)"

def transcribe_speech(recognizer, api_choice, language_code):
    """
    Handles the entire speech recognition process, including microphone input,
    API selection, and enhanced error handling.
    """
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        st.info("Speak...")
      
        
        audio_text = None
        
        if st.session_state.get('is_listening', False):
            try:
                with st.spinner("Listening..."):
                    audio_text = recognizer.listen(source, timeout=10, phrase_time_limit=30)
                st.info("🧠 Transcribing...")

            except sr.WaitTimeoutError:
                return "No speech detected. Please try speaking louder or sooner."
            except Exception as e:
                return f"An unexpected error occurred during listening: {e}"
        else:
            return "Speech recognition is paused. Press 'Start Listening' to begin."

        if audio_text:
            try:
                if api_choice == "google":
                    text = recognizer.recognize_google(audio_text, language=language_code)
                    return text
                elif api_choice == "sphinx":
                    text = recognizer.recognize_sphinx(audio_text, language=language_code.split('-')[0]) # Sphinx often uses simpler codes (e.g., 'en')
                    return text
                else:
                    return "Error: Selected API is not supported."

            except sr.UnknownValueError:
                if api_choice == "google":
                    return "Google Speech Recognition could not understand audio."
                elif api_choice == "sphinx":
                    return "Sphinx could not understand audio. (Is the correct language model installed?)"
            except sr.RequestError as e:
                if api_choice == "google":
                    return f"Could not request results from Google Speech Recognition service; check your internet connection or API key. Error: {e}"
                elif api_choice == "sphinx":
                    return f"Sphinx Error: {e}"
            except Exception as e:
                return f"An unexpected transcription error occurred: {e}"
        else:
            return "Awaiting 'Start Listening' to capture audio."


def main():
    st.set_page_config(page_title="Enhanced Speech Recognition App", layout="centered")
    st.title("🗣️ Enhanced Speech Recognition App")
    st.markdown("Use the controls to configure your preferences, then click **'Start Listening'**.")

    r = sr.Recognizer()

    if 'is_listening' not in st.session_state:
        st.session_state['is_listening'] = False
    if 'transcribed_text' not in st.session_state:
        st.session_state['transcribed_text'] = "Transcription will appear here."

    st.sidebar.header("⚙️ Settings")
    
    api_name = st.sidebar.selectbox(
        "Select Speech Recognition API",
        list(API_OPTIONS.keys())
    )
    api_choice = API_OPTIONS[api_name]
    
    selected_language_name = st.sidebar.selectbox(
        "Select Language",
        list(LANGUAGE_CODES.keys()),
        index=list(LANGUAGE_CODES.keys()).index(DEFAULT_LANGUAGE)
    )
    language_code = LANGUAGE_CODES[selected_language_name]
    
    st.sidebar.write(f"**Selected API:** {api_name}")
    st.sidebar.write(f"**Language Code:** `{language_code}`")
    
    st.markdown("---")

    col1, col2 = st.columns(2)
    
    if st.session_state['is_listening']:
        if col1.button("Stop Listening (Stop/Pause)", use_container_width=True):
            st.session_state['is_listening'] = False
            st.experimental_rerun()
    else:
        if col1.button("Start Listening (Record)", use_container_width=True, type="primary"):
            st.session_state['is_listening'] = True
            st.session_state['transcribed_text'] = "Listening... Press 'Stop Listening' once you are finished speaking."
            st.experimental_rerun()

    if st.session_state['is_listening']:
        text = transcribe_speech(r, api_choice, language_code)
        
        if text not in ["No speech detected. Please try speaking louder or sooner.", 
                        "Awaiting 'Start Listening' to capture audio."]:
            st.session_state['transcribed_text'] = text
            st.session_state['is_listening'] = False
            st.experimental_rerun()

    st.subheader("📝 Transcription Result")
    st.code(st.session_state['transcribed_text'], language='text')

    if st.session_state['transcribed_text'] not in ["Transcription will appear here.", 
                                                    "Listening... Press 'Stop Listening' once you are finished speaking."]:
        text_to_save = st.session_state['transcribed_text']
        
        bio = io.BytesIO(text_to_save.encode('utf-8'))
        
        col2.download_button(
            label="💾 Save Transcription to .txt",
            data=bio,
            file_name="speech_transcription.txt",
            mime="text/plain",
            use_container_width=True
        )
        st.success("Transcription ready for download!")

if __name__ == "__main__":
    main()