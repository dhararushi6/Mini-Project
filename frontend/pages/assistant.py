
import streamlit as st
from frontend.translations import TRANSLATIONS
import io
import speech_recognition as sr

SPEECH_LANGUAGES = {
    "English": "en-IN",
    "Hindi": "hi-IN",
    "Kannada": "kn-IN",
    "Tamil": "ta-IN",
    "Telugu": "te-IN",
    "Marathi": "mr-IN",
    "Bengali": "bn-IN",
    "Malayalam": "ml-IN",
    "Gujarati": "gu-IN",
}


def transcribe_audio(audio, language):
    recognizer = sr.Recognizer()

    audio_file = io.BytesIO(audio.getvalue())

    with sr.AudioFile(audio_file) as source:
        audio_data = recognizer.record(source)

    speech_language = SPEECH_LANGUAGES.get(language, "en-IN")

    transcript = recognizer.recognize_google(
        audio_data,
        language=speech_language
    )

    return transcript


ASSISTANT_TRANSLATIONS = {
    "English": {
        "eyebrow": "LEGAL RESEARCH • MULTILINGUAL SUPPORT",
        "title": "Ask with",
        "highlight": "confidence.",
        "description": "Understand legal information through clear explanations grounded in official sources.",
        "heading": "What would you like to understand?",
        "question": "Your legal question",
        "placeholder": "Describe your situation or ask a question about your legal rights...",
        "voice": "Or record your question",
        "evidence": "Evidence-first answers",
        "evidence_desc": "Answers will be connected to relevant legal provisions and official source references.",
        "explore": "Explore legal information →",
        "empty": "Please enter a question or record your voice first.",
        "captured": "Your question has been captured. Backend answer generation and voice transcription will be connected in a later integration step.",
        "disclaimer": "NyayaSetu provides legal information, not a substitute for advice from a qualified legal professional.",
    },

    "Hindi": {
        "eyebrow": "कानूनी शोध • बहुभाषी सहायता",
        "title": "पूछें",
        "highlight": "आत्मविश्वास के साथ।",
        "description": "आधिकारिक स्रोतों पर आधारित सरल व्याख्याओं के माध्यम से कानूनी जानकारी समझें।",
        "heading": "आप क्या समझना चाहते हैं?",
        "question": "आपका कानूनी प्रश्न",
        "placeholder": "अपनी स्थिति बताएं या अपने कानूनी अधिकारों के बारे में प्रश्न पूछें...",
        "voice": "या अपना प्रश्न रिकॉर्ड करें",
        "evidence": "प्रमाण-आधारित उत्तर",
        "evidence_desc": "उत्तर संबंधित कानूनी प्रावधानों और आधिकारिक स्रोतों से जोड़े जाएंगे।",
        "explore": "कानूनी जानकारी देखें →",
        "empty": "कृपया पहले अपना प्रश्न लिखें या आवाज़ रिकॉर्ड करें।",
        "captured": "आपका प्रश्न दर्ज कर लिया गया है। बैकएंड उत्तर निर्माण और आवाज़ का लिप्यंतरण बाद के एकीकरण चरण में जोड़ा जाएगा।",
        "disclaimer": "NyayaSetu कानूनी जानकारी प्रदान करता है, यह योग्य कानूनी पेशेवर की सलाह का विकल्प नहीं है।",
    },

    "Kannada": {
        "eyebrow": "ಕಾನೂನು ಸಂಶೋಧನೆ • ಬಹುಭಾಷಾ ಬೆಂಬಲ",
        "title": "ಆತ್ಮವಿಶ್ವಾಸದಿಂದ",
        "highlight": "ಪ್ರಶ್ನೆ ಕೇಳಿ.",
        "description": "ಅಧಿಕೃತ ಮೂಲಗಳ ಆಧಾರದ ಮೇಲೆ ಸರಳ ವಿವರಣೆಗಳ ಮೂಲಕ ಕಾನೂನು ಮಾಹಿತಿಯನ್ನು ಅರ್ಥಮಾಡಿಕೊಳ್ಳಿ.",
        "heading": "ನೀವು ಏನನ್ನು ತಿಳಿದುಕೊಳ್ಳಲು ಬಯಸುತ್ತೀರಿ?",
        "question": "ನಿಮ್ಮ ಕಾನೂನು ಪ್ರಶ್ನೆ",
        "placeholder": "ನಿಮ್ಮ ಪರಿಸ್ಥಿತಿಯನ್ನು ವಿವರಿಸಿ ಅಥವಾ ನಿಮ್ಮ ಕಾನೂನು ಹಕ್ಕುಗಳ ಬಗ್ಗೆ ಪ್ರಶ್ನೆ ಕೇಳಿ...",
        "voice": "ಅಥವಾ ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ಧ್ವನಿಯಾಗಿ ದಾಖಲಿಸಿ",
        "evidence": "ಸಾಕ್ಷ್ಯಾಧಾರಿತ ಉತ್ತರಗಳು",
        "evidence_desc": "ಉತ್ತರಗಳನ್ನು ಸಂಬಂಧಿತ ಕಾನೂನು ನಿಯಮಗಳು ಮತ್ತು ಅಧಿಕೃತ ಮೂಲಗಳೊಂದಿಗೆ ಜೋಡಿಸಲಾಗುತ್ತದೆ.",
        "explore": "ಕಾನೂನು ಮಾಹಿತಿಯನ್ನು ಅನ್ವೇಷಿಸಿ →",
        "empty": "ದಯವಿಟ್ಟು ಮೊದಲು ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ನಮೂದಿಸಿ ಅಥವಾ ಧ್ವನಿಯನ್ನು ದಾಖಲಿಸಿ.",
        "captured": "ನಿಮ್ಮ ಪ್ರಶ್ನೆಯನ್ನು ದಾಖಲಿಸಲಾಗಿದೆ. ಬ್ಯಾಕೆಂಡ್ ಉತ್ತರ ರಚನೆ ಮತ್ತು ಧ್ವನಿ ಲಿಪ್ಯಂತರವನ್ನು ಮುಂದಿನ ಏಕೀಕರಣ ಹಂತದಲ್ಲಿ ಸೇರಿಸಲಾಗುತ್ತದೆ.",
        "disclaimer": "NyayaSetu ಕಾನೂನು ಮಾಹಿತಿಯನ್ನು ಒದಗಿಸುತ್ತದೆ. ಇದು ಅರ್ಹ ಕಾನೂನು ವೃತ್ತಿಪರರ ಸಲಹೆಗೆ ಪರ್ಯಾಯವಲ್ಲ.",
    }
}

RESULT_TRANSLATIONS = {
    "English": {
        "title": "Answer & source verification",
        "status": "Backend not connected yet",
        "description": "Your legal answer will appear here once the RAG API is connected.",
        "evidence": "Evidence required for a trustworthy answer",
        "source_name": "Official source name",
        "provision": "Act and section number",
        "passage": "Exact supporting legal passage",
        "url": "Original official source link",
        "jurisdiction": "Applicable jurisdiction",
        "verified": "Source verification date",
    },
    "Hindi": {
        "title": "उत्तर और स्रोत सत्यापन",
        "status": "बैकएंड अभी जुड़ा नहीं है",
        "description": "RAG API जुड़ने के बाद आपका कानूनी उत्तर यहाँ दिखाई देगा।",
        "evidence": "विश्वसनीय उत्तर के लिए आवश्यक प्रमाण",
        "source_name": "आधिकारिक स्रोत का नाम",
        "provision": "अधिनियम और धारा संख्या",
        "passage": "समर्थन करने वाला वास्तविक कानूनी अंश",
        "url": "मूल आधिकारिक स्रोत लिंक",
        "jurisdiction": "लागू क्षेत्राधिकार",
        "verified": "स्रोत सत्यापन की तारीख",
    },
    "Kannada": {
        "title": "ಉತ್ತರ ಮತ್ತು ಮೂಲ ಪರಿಶೀಲನೆ",
        "status": "ಬ್ಯಾಕೆಂಡ್ ಇನ್ನೂ ಸಂಪರ್ಕಗೊಂಡಿಲ್ಲ",
        "description": "RAG API ಸಂಪರ್ಕಿಸಿದ ನಂತರ ನಿಮ್ಮ ಕಾನೂನು ಉತ್ತರ ಇಲ್ಲಿ ಕಾಣಿಸುತ್ತದೆ.",
        "evidence": "ವಿಶ್ವಾಸಾರ್ಹ ಉತ್ತರಕ್ಕೆ ಅಗತ್ಯವಾದ ಸಾಕ್ಷ್ಯ",
        "source_name": "ಅಧಿಕೃತ ಮೂಲದ ಹೆಸರು",
        "provision": "ಕಾಯ್ದೆ ಮತ್ತು ಸೆಕ್ಷನ್ ಸಂಖ್ಯೆ",
        "passage": "ಬೆಂಬಲಿಸುವ ನಿಖರ ಕಾನೂನು ಪಠ್ಯ",
        "url": "ಮೂಲ ಅಧಿಕೃತ ಲಿಂಕ್",
        "jurisdiction": "ಅನ್ವಯಿಸುವ ನ್ಯಾಯವ್ಯಾಪ್ತಿ",
        "verified": "ಮೂಲ ಪರಿಶೀಲನೆಯ ದಿನಾಂಕ",
    }
}



def show_assistant():

    # Use the main application language
    language = st.session_state.get("app_language", "English")

    # Fallback for other languages
    t = ASSISTANT_TRANSLATIONS.get(
        language,
        ASSISTANT_TRANSLATIONS["English"]
    )

    st.markdown(
        f'<div class="eyebrow">{t["eyebrow"]}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="hero-title">{t["title"]} '
        f'<span>{t["highlight"]}</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="muted-text">{t["description"]}</div>',
        unsafe_allow_html=True
    )

    st.write("")
    st.write("")

    st.markdown(f"### {t['heading']}")
    if "pending_voice_text" in st.session_state:
        st.session_state["legal_question"] = st.session_state.pop(
        "pending_voice_text"
    )

    question = st.text_area(
        t["question"],
        placeholder=t["placeholder"],
        height=150,
        label_visibility="collapsed",
        key="legal_question"
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        if hasattr(st, "audio_input"):
            audio = st.audio_input(t["voice"])
            if audio is not None:
                if st.button("Transcribe recording", key="transcribe_voice"):
                    try:
                        transcript = transcribe_audio(audio, language)

                        st.session_state["pending_voice_text"] = transcript

                        st.success("Voice transcribed. Please review the text.")
                        st.rerun()

                    except sr.UnknownValueError:
                        st.error("Could not understand the recording. Please try again.")

                    except sr.RequestError:
                         st.error("Speech recognition service unavailable. Check your internet connection.")

                    except Exception as e:
                         st.error(f"Could not process recording: {e}")
        else:
            audio = None
            st.caption("Voice input is not supported by this Streamlit version.")

    with col2:
        st.markdown(
            f"""
            <div class="feature-card" style="min-height:120px;">
                <div class="feature-title">{t["evidence"]}</div>
                <div class="feature-description">
                    {t["evidence_desc"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")

    
    if st.button(t["explore"], use_container_width=True):

        if not question.strip() and audio is None:
            st.warning(t["empty"])

        else:
            st.session_state["submitted_question"] = question.strip()
            st.session_state["show_answer_panel"] = True

            if audio is not None and not question.strip():
                st.info(
                    "Voice recording captured. "
                    "Transcription will be connected with the backend."
                )

    # Answer and evidence panel
    if st.session_state.get("show_answer_panel", False):

        result_t = RESULT_TRANSLATIONS.get(
            language,
            RESULT_TRANSLATIONS["English"]
        )

        st.write("")
        st.markdown(f"### {result_t['title']}")

        with st.container(border=True):

            st.markdown(f"**{result_t['status']}**")
            st.info(result_t["description"])

            submitted_question = st.session_state.get(
                "submitted_question", ""
            )

            if submitted_question:
                st.markdown("**Your question**")
                st.write(submitted_question)

            st.divider()

            st.markdown(f"#### {result_t['evidence']}")

            evidence_fields = [
                result_t["source_name"],
                result_t["provision"],
                result_t["passage"],
                result_t["url"],
                result_t["jurisdiction"],
                result_t["verified"],
            ]

            for field in evidence_fields:
                st.markdown(f"- {field}")

            st.caption(
                "No legal answer or source has been verified yet. "
                "This panel is ready for backend integration."
            )

    st.caption(t["disclaimer"])

