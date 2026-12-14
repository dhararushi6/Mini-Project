"""Browser speech output. It does not assert that legal meaning is verified."""
import streamlit as st
import hashlib
import re
import sys

from frontend.services.local_speech import make_local_audio


def speech_text(text: str) -> str:
    """Remove citation markers and Markdown while retaining the complete answer."""
    text = re.sub(r"\[\s*Source\s+\d+\s*\]", "", text, flags=re.I)
    text = re.sub(r"\[([^\]]+)\]\(https?://[^)]+\)", r"\1", text)
    text = re.sub(r"(?m)^\s*(?:#{1,6}|[-*•])\s*", "", text)
    return re.sub(r"[*_`]+", "", text).strip()

_reader = st.components.v2.component(
    "answer_speech",
    html="<div class='controls'><button id='read' type='button'></button><button id='stop' type='button' disabled></button><span id='status' role='status' aria-live='polite'></span></div>",
    css="""
.controls { display: flex; flex-wrap: wrap; align-items: center; gap: .5rem; }
button { font: inherit; color: var(--st-text-color); background: var(--st-secondary-background-color);
  border: 1px solid var(--st-border-color); border-radius: var(--st-button-radius); padding: .4rem .75rem; cursor: pointer; }
button:hover:not(:disabled), button:focus-visible { border-color: var(--st-primary-color); }
button:disabled { opacity: .5; cursor: default; }
#status { font-size: .875rem; color: var(--st-text-color); }
""",
    js="""
export default function({parentElement, data}) {
  const read = parentElement.querySelector('#read');
  const stop = parentElement.querySelector('#stop');
  const status = parentElement.querySelector('#status');
  read.textContent = data.readLabel;
  stop.textContent = data.stopLabel;
  if (!('speechSynthesis' in window)) {
    read.disabled = true;
    status.textContent = data.unsupported;
    return;
  }
  const synth = window.speechSynthesis;
  // Some browsers populate the voice list asynchronously after the first call.
  synth.getVoices();
  let run = 0;
  let speaking = false;
  function finish(message) {
    speaking = false;
    stop.disabled = true;
    status.textContent = message;
  }
  // Short utterances avoid browser time limits on long legal answers.
  function chunks(text) {
    const words = text.trim().split(/\\s+/u);
    const parts = [];
    let current = '';
    for (const word of words) {
      if (current && current.length + word.length + 1 > 200) {
        parts.push(current);
        current = '';
      }
      current += (current ? ' ' : '') + word;
    }
    if (current) parts.push(current);
    return parts;
  }
  read.onclick = () => {
    run += 1;
    const currentRun = run;
    synth.cancel();
    const voices = synth.getVoices();
    const lang = data.lang.toLowerCase();
    const base = lang.split('-')[0];
    const voice = voices.find(v => v.lang.toLowerCase() === lang)
      || voices.find(v => v.lang.toLowerCase().split('-')[0] === base);
    if (!voice && base !== 'en') { finish(data.noVoice); return; }
    const parts = chunks(data.text);
    if (!parts.length) { finish(data.empty); return; }
    let index = 0;
    speaking = true;
    stop.disabled = false;
    status.textContent = data.speaking;
    function next() {
      if (!speaking || run !== currentRun) return;
      if (index === parts.length) { finish(data.finished); return; }
      const utterance = new SpeechSynthesisUtterance(parts[index++]);
      utterance.lang = data.lang;
      if (voice) utterance.voice = voice;
      utterance.rate = 0.9;
      utterance.onend = next;
      utterance.onerror = () => { if (run === currentRun) finish(data.failed); };
      synth.speak(utterance);
    }
    next();
  };
  stop.onclick = () => { run += 1; synth.cancel(); finish(data.stopped); };
  return () => {
    if (speaking) { run += 1; synth.cancel(); }
    read.onclick = null;
    stop.onclick = null;
  };
}
""",
)


def read_answer(text: str, language: str, *, key: str = "read_answer_aloud") -> None:
    labels = {
        "English": ("Read answer aloud", "Stop", "Speaking…", "Finished.", "Stopped.", "No matching voice is available for this language."),
        "Hindi": ("उत्तर सुनें", "रोकें", "पढ़ा जा रहा है…", "पूरा हुआ।", "रोक दिया गया।", "इस उपकरण पर हिंदी आवाज़ उपलब्ध नहीं है।"),
        "Kannada": ("ಉತ್ತರವನ್ನು ಆಲಿಸಿ", "ನಿಲ್ಲಿಸಿ", "ಓದುತ್ತಿದೆ…", "ಪೂರ್ಣಗೊಂಡಿದೆ.", "ನಿಲ್ಲಿಸಲಾಗಿದೆ.", "ಈ ಸಾಧನದಲ್ಲಿ ಕನ್ನಡ ಧ್ವನಿ ಲಭ್ಯವಿಲ್ಲ."),
    }
    read, stop, speaking, finished, stopped, no_voice = labels.get(language, labels["English"])
    _reader(data={"text": speech_text(text), "lang": {"English": "en-IN", "Hindi": "hi-IN", "Kannada": "kn-IN"}.get(language, "en-IN"),
                  "readLabel": read, "stopLabel": stop, "speaking": speaking, "finished": finished,
                  "stopped": stopped, "noVoice": no_voice, "empty": "There is no answer to read.",
                  "unsupported": "Speech output is unavailable in this browser.",
                  "failed": "Browser speech failed. Try the local audio player below."}, key=key)
    if sys.platform == "win32":
        st.caption("If browser speech fails, prepare audio using an installed Windows voice. This step stays on the computer running the app.")
        answer = speech_text(text)
        context = hashlib.sha256((language + "\0" + answer).encode("utf-8")).hexdigest()
        if st.button("Prepare local audio player", key=f"{key}_prepare"):
            st.session_state.pop(f"{key}_audio", None)
            try:
                with st.spinner("Preparing audio…"):
                    st.session_state[f"{key}_audio"] = (context, make_local_audio(answer, language))
            except RuntimeError as exc:
                st.warning(str(exc))
        stored = st.session_state.get(f"{key}_audio")
        if stored and stored[0] == context:
            st.audio(stored[1], format="audio/wav")
