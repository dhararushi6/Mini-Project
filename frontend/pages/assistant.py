
import streamlit as st
from frontend.translations import TRANSLATIONS
import io
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import speech_recognition as sr
from frontend.components.speech import read_answer
from frontend.pages.deadlines import show_deadline_panel
from frontend.services.intake import suggest_issue


def ask_rag(question, language, confirmed_facts, domain="consumer", back_translate=False, *, on_progress=None):
    facts = [f"{key}: {', '.join(map(str, value)) if isinstance(value, list) else value}"
             for key, value in confirmed_facts.items() if value]
    payload = json.dumps({"question": question, "language": {"English": "en", "Hindi": "hi", "Kannada": "kn"}.get(language, "en"),
                          "state": "Karnataka", "domain": domain, "confirmed_facts": facts[:30],
                          "request_back_translation": back_translate}).encode("utf-8")
    url = os.getenv("LEGAL_API_URL", "http://127.0.0.1:8000").rstrip("/")
    request = Request(f"{url}/rag/answer/stream", data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        try:
            with urlopen(request, timeout=120) as response:
                for line in response:
                    event = json.loads(line.decode("utf-8"))
                    if on_progress:
                        on_progress(event)
                    if event.get("stage") == "complete":
                        return event["answer"]
                    if event.get("stage") == "error":
                        raise RuntimeError(event.get("message", "The legal API could not prepare an answer."))
                raise RuntimeError("The answer was interrupted. Please try again.")
        except HTTPError as exc:
            if exc.code != 404:
                raise
            # Keep the interface usable until an older running backend is restarted.
            legacy = Request(f"{url}/rag/answer", data=payload, headers={"Content-Type": "application/json"}, method="POST")
            with urlopen(legacy, timeout=420) as response:
                return json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"Legal API returned HTTP {exc.code}.") from exc
    except (URLError, TimeoutError, OSError, ValueError, KeyError) as exc:
        raise RuntimeError("Could not reach the legal API. Check that the backend is running.") from exc


def answer_progress(status, preview):
    """Show a citation-checked answer as soon as it is ready for translation."""
    labels = {
        "loading": "Preparing the local source index…",
        "retrieving": "Finding relevant official sources…",
        "generating": "Sources found. Preparing the answer…",
        "checking_citations": "Checking the answer's source markers…",
        "translating": "Answer ready. Preparing the back-translation…",
        "retrying_translation": "Retrying the back-translation…",
    }

    def update(event):
        stage = event.get("stage")
        if stage in labels:
            status.update(label=labels[stage])
        if stage == "translating" and event.get("answer"):
            with preview.container(border=True):
                st.caption("Answer ready. The translation is still being prepared; check the sources when the full result appears.")
                st.write(event["answer"].get("answer", ""))

    return update


def show_back_translation(result):
    if result.get("back_translation"):
        st.subheader("Back-translation for review")
        st.write(result["back_translation"])
        st.warning("Compare this with the official source. Back-translation is not a verified meaning or accuracy score.")
        if result.get("meaning_similarity") is not None:
            st.caption(f"Uncalibrated semantic similarity to cited indexed text: {result['meaning_similarity']:.2f}. This does not test legal entailment or certify translation.")
    elif result.get("meaning_review_status") == "unavailable":
        st.warning("Back-translation was unavailable; meaning has not been checked. You can try the question again.")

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

    show_deadline_panel(key_prefix="assistant_")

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
    suggestion = suggest_issue(question)
    if suggestion:
        st.caption(f"Keyword suggestion: {suggestion}. Confirm or change the issue using the selector above; this is not a legal classification.")

    col1, col2 = st.columns([1, 1])

    with col1:
        if hasattr(st, "audio_input"):
            audio = st.audio_input(t["voice"])
            st.caption("Transcription sends the recording to Google's speech-recognition service when you press Transcribe.")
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

    st.caption("Questions are sent to the configured language-model provider. Avoid entering sensitive information unless you want to share it with that provider.")
    include_facts = st.checkbox("Include my confirmed document facts in this question", value=False)
    back_translate = False
    if language != "English":
        back_translate = st.checkbox("Back-translate the answer for my review", value=False,
                                     help="This makes another request to the language-model provider. It does not certify legal meaning.")
    domain = {"Consumer": "consumer", "Homebuyer / builder": "housing", "Tenant / rental": "tenancy"}.get(
        st.session_state.get("issue_type", "Consumer"), "consumer")
    facts_to_send = st.session_state.get("confirmed_facts", {}) if include_facts else {}
    current_context = (question.strip(), language, domain, include_facts, back_translate,
                       json.dumps(facts_to_send, ensure_ascii=False, sort_keys=True))
    if domain != "consumer":
        st.info("This issue path has limited source coverage. The app will abstain if relevant sources are not indexed.")

    
    if st.button(t["explore"], width="stretch"):

        if len(question.strip()) < 3:
            st.warning(t["empty"])

        else:
            st.session_state.pop("rag_result", None)
            st.session_state.pop("confirm_speech_review", None)
            try:
                with st.status("Preparing the local source index…", expanded=True) as status:
                    preview = st.empty()
                    st.session_state["rag_result"] = ask_rag(question.strip(), language, facts_to_send, domain, back_translate,
                                                             on_progress=answer_progress(status, preview))
                    preview.empty()
                    status.update(label="Answer ready for review", state="complete", expanded=False)
                st.session_state["submitted_question"] = question.strip()
                st.session_state["rag_result_context"] = current_context
            except RuntimeError as exc:
                st.error(str(exc))

    # Answer and evidence panel
    if st.session_state.get("rag_result") and st.session_state.get("rag_result_context") != current_context:
        st.info("The question, issue, language or sharing choices changed. Ask again to update the answer.")
    elif st.session_state.get("rag_result"):

        result_t = RESULT_TRANSLATIONS.get(
            language,
            RESULT_TRANSLATIONS["English"]
        )

        st.write("")
        st.markdown(f"### {result_t['title']}")

        with st.container(border=True):

            result = st.session_state["rag_result"]

            submitted_question = st.session_state.get(
                "submitted_question", ""
            )

            if submitted_question:
                st.markdown("**Your question**")
                st.write(submitted_question)

            answer_col, source_col = st.columns(2, wrap=False)
            with answer_col:
                st.subheader("Answer")
                st.caption("Generated draft for review. Citation markers alone do not establish that a claim is supported.")
                st.write(result.get("answer", "No answer returned."))
                st.caption("Speech uses the browser or device voice service; language availability and privacy depend on that service.")
                read_answer(result.get("answer", ""), language, key="assistant_speech")
                show_back_translation(result)
            with source_col:
                st.subheader("Indexed sources")
                st.caption("Check the official document. Indexed text may be a short extract or a summary, and citations do not independently prove every claim.")
                for index, citation in enumerate(result.get("citations", []), 1):
                    st.markdown(f"**Source {index}: {citation.get('label', 'Official source')}**")
                    kind = citation.get("text_kind", "unknown")
                    st.caption({"summary": "Indexed text: summary, not a quotation.", "extracted": "Indexed text: extracted from a PDF; check the original page.", "unknown": "Indexed text type is unknown; check the original source."}.get(kind, "Indexed text type is unknown; check the original source."))
                    if citation.get("text"):
                        st.write(citation["text"])
                    if citation.get("effective_date"):
                        st.caption(f"Date in index: {citation['effective_date']}")
                    st.link_button("Open official source", citation["url"], key=f"rag_source_{index}")
                if not result.get("citations"):
                    st.info("No matching source was returned.")
            if result.get("safety_notice"):
                st.caption(result["safety_notice"])
            for item in result.get("missing_information", []):
                st.info(item)

    st.caption(t["disclaimer"])

