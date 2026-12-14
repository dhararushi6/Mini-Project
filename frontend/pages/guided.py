"""A step-by-step preparation journey using the existing app services."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import speech_recognition as sr
import streamlit as st

from frontend.components.speech import read_answer
from frontend.components.submission import show_submission_guidance
from frontend.pages.assistant import answer_progress, ask_rag, show_back_translation, transcribe_audio
from frontend.pages.deadlines import show_deadline_panel
from frontend.pages.documents import show_documents
from frontend.services.evidence_review import compare_case, missing_evidence_prompts, possible_conflicts
from frontend.services.intake import spoken_case_details, suggest_issue
from frontend.services.draft_export import draft_docx


ISSUES = ["Consumer", "Homebuyer / builder", "Tenant / rental"]
DOMAINS = {"Consumer": "consumer", "Homebuyer / builder": "housing", "Tenant / rental": "tenancy"}
SITUATIONS = {
    "Consumer": ["Order not delivered", "Refund or payment problem", "Defective product", "Problem with a service", "Something else"],
    "Homebuyer / builder": ["Delayed possession", "Payment or refund problem", "Construction or project issue", "Something else"],
    "Tenant / rental": ["Security deposit", "Repairs or maintenance", "Rent or payment", "Notice or eviction", "Something else"],
}
OUTCOMES = ["Refund", "Replacement", "Repair", "Compensation", "An explanation or response", "Not sure yet", "Other (type your own)"]
GUIDED_TEXT = {
    "Consumer": ("उपभोक्ता", "ಗ್ರಾಹಕ"), "Homebuyer / builder": ("घर खरीदार / बिल्डर", "ಮನೆ ಖರೀದಿದಾರ / ನಿರ್ಮಾಪಕ"),
    "Tenant / rental": ("किरायेदार / किराया", "ಬಾಡಿಗೆದಾರ / ಬಾಡಿಗೆ"),
    "Order not delivered": ("ऑर्डर नहीं मिला", "ಆರ್ಡರ್ ತಲುಪಿಲ್ಲ"),
    "Refund or payment problem": ("रिफंड या भुगतान की समस्या", "ಮರುಪಾವತಿ ಅಥವಾ ಪಾವತಿ ಸಮಸ್ಯೆ"),
    "Defective product": ("खराब उत्पाद", "ದೋಷಯುಕ್ತ ಉತ್ಪನ್ನ"), "Problem with a service": ("सेवा की समस्या", "ಸೇವೆಯ ಸಮಸ್ಯೆ"),
    "Something else": ("अन्य", "ಇತರೆ"), "Refund": ("रिफंड", "ಮರುಪಾವತಿ"), "Replacement": ("बदला हुआ उत्पाद", "ಬದಲಿ"),
    "Repair": ("मरम्मत", "ದುರಸ್ತಿ"), "Compensation": ("मुआवज़ा", "ಪರಿಹಾರ"),
    "An explanation or response": ("जवाब या स्पष्टीकरण", "ವಿವರಣೆ ಅಥವಾ ಉತ್ತರ"), "Not sure yet": ("अभी निश्चित नहीं", "ಇನ್ನೂ ಖಚಿತವಾಗಿಲ್ಲ"),
    "Other (type your own)": ("अन्य (खुद लिखें)", "ಇತರೆ (ನೀವೇ ಬರೆಯಿರಿ)"),
    "1. Tell us what happened": ("1. बताएं क्या हुआ", "1. ಏನಾಯಿತು ಎಂದು ತಿಳಿಸಿ"),
    "What kind of problem is it?": ("यह किस तरह की समस्या है?", "ಇದು ಯಾವ ರೀತಿಯ ಸಮಸ್ಯೆ?"),
    "Which situation is closest?": ("कौन सी स्थिति सबसे करीब है?", "ಯಾವ ಪರಿಸ್ಥಿತಿ ಹತ್ತಿರವಾಗಿದೆ?"),
    "Describe your problem": ("अपनी समस्या बताएं", "ನಿಮ್ಮ ಸಮಸ್ಯೆಯನ್ನು ವಿವರಿಸಿ"),
    "Or record your problem": ("या अपनी समस्या रिकॉर्ड करें", "ಅಥವಾ ನಿಮ್ಮ ಸಮಸ್ಯೆಯನ್ನು ಧ್ವನಿಮುದ್ರಿಸಿ"),
    "Your name": ("आपका नाम", "ನಿಮ್ಮ ಹೆಸರು"), "Seller, company or other party": ("विक्रेता, कंपनी या दूसरा पक्ष", "ಮಾರಾಟಗಾರ, ಕಂಪನಿ ಅಥವಾ ಇತರ ಪಕ್ಷ"),
    "When did it happen?": ("यह कब हुआ?", "ಇದು ಯಾವಾಗ ಸಂಭವಿಸಿತು?"), "Amount involved, if any": ("राशि, यदि कोई हो", "ಮೊತ್ತ, ಇದ್ದರೆ"),
    "What outcome would you like?": ("आप क्या परिणाम चाहते हैं?", "ನಿಮಗೆ ಯಾವ ಫಲಿತಾಂಶ ಬೇಕು?"),
    "Review my problem →": ("मेरी समस्या की समीक्षा करें →", "ನನ್ನ ಸಮಸ್ಯೆಯನ್ನು ಪರಿಶೀಲಿಸಿ →"),
    "2. Review your problem": ("2. अपनी समस्या जांचें", "2. ನಿಮ್ಮ ಸಮಸ್ಯೆಯನ್ನು ಪರಿಶೀಲಿಸಿ"),
    "3. Add documents, if you have them": ("3. दस्तावेज़ जोड़ें, यदि हों", "3. ದಾಖಲೆಗಳಿದ್ದರೆ ಸೇರಿಸಿ"),
    "4. Explore what to do next": ("4. आगे के कदम जानें", "4. ಮುಂದಿನ ಕ್ರಮಗಳನ್ನು ತಿಳಿಯಿರಿ"),
    "5. Review your complaint draft": ("5. शिकायत का मसौदा जांचें", "5. ನಿಮ್ಮ ದೂರು ಕರಡನ್ನು ಪರಿಶೀಲಿಸಿ"),
    "Analyze my case": ("मेरे मामले का विश्लेषण करें", "ನನ್ನ ಪ್ರಕರಣವನ್ನು ವಿಶ್ಲೇಷಿಸಿ"),
    "Prepare a complaint draft →": ("शिकायत का मसौदा बनाएं →", "ದೂರು ಕರಡು ಸಿದ್ಧಪಡಿಸಿ →"),
}


def gt(text: str) -> str:
    language = st.session_state.get("app_language", "English")
    translated = GUIDED_TEXT.get(text)
    return translated[0 if language == "Hindi" else 1] if translated and language in {"Hindi", "Kannada"} else text
DOCUMENT_HINTS = {
    "Consumer": ["Receipt or order confirmation", "Messages with the seller", "Proof of payment or refund request"],
    "Homebuyer / builder": ["Agreement or allotment letter", "Payment receipts", "Possession date and correspondence"],
    "Tenant / rental": ["Rental agreement", "Deposit or rent receipts", "Notices and correspondence"],
}


def make_draft(case: dict, evidence: list[dict]) -> str:
    """Use only information supplied or confirmed by the user."""
    field = lambda key: case.get(key, "").strip() or "[Not provided — review]"
    lines = ["COMPLAINT PREPARATION DRAFT", "For user review; not an official form or legal advice.",
             "", "To: [Confirm the appropriate authority]", f"From: {field('name')}",
             f"Regarding: {field('opponent')}", f"Issue type: {field('issue')}",
             f"Problem selected: {field('situation')}",
             f"Date mentioned: {field('date')}", f"Amount mentioned: {field('amount')}",
             "", "What happened:", field("problem"), "", "Resolution requested:", field("resolution")]
    if evidence:
        lines.extend(["", "Document facts confirmed by the user:"])
        for item in evidence:
            page = f", page {item['source_page']}" if item.get("source_page") else ""
            lines.append(f"- {item['field']}: {item['value']} ({item['filename']}{page}; {item['provenance']})")
    else:
        lines.extend(["", "Documents: [None selected for this draft]"])
    lines.extend(["", "Review all facts, supporting documents, the correct authority and any time limit before use.",
                  "This app does not submit the complaint."])
    lines.extend(["", "Evidence index and review questions"])
    for item in evidence:
        lines.append(item["filename"] + " — " + item["field"])
        lines.extend(item.get("source_lines", []))
    lines.extend(missing_evidence_prompts(case, evidence) + possible_conflicts(evidence) + compare_case(case, evidence))
    sections = {
        "Consumer": ["Order reference", "Purchase and delivery history", "Seller response"],
        "Tenant / rental": ["Property address", "Rental period and deposit", "Notice and payment history"],
        "Homebuyer / builder": ["Project registration", "Unit and agreement", "Promised and actual possession"],
    }
    lines.extend(["", "Additional details to review"])
    lines.extend(f"{label}: [complete if applicable]" for label in sections.get(case.get("issue"), []))
    lines.extend(DOCUMENT_HINTS.get(case.get("issue"), []))
    return "\n".join(lines)


def _move(step: int) -> None:
    st.session_state["guided_step"] = step
    st.rerun()


def _show_accuracy(result: dict, issue: str) -> None:
    st.subheader("Retrieval results for this case")
    citations = result.get("citations", [])
    st.metric("Indexed source passages returned", len(citations))
    if result.get("sufficient_evidence") is False or not citations:
        st.info("The analysis could not produce a supported answer from the retrieved sources. Review the information above.")
    else:
        st.caption("These are the actual passages returned for this case, shown above. Their relevance and the answer's legal correctness require review; no case accuracy percentage has been established.")
    report = Path(__file__).resolve().parents[2] / "data/processed/demo_retrieval_evaluation.json"
    try:
        data = json.loads(report.read_text(encoding="utf-8"))
        cases = [case for case in data.get("cases", []) if case.get("domain") == DOMAINS.get(issue)]
        if not cases:
            return
        hits = sum(bool(case.get("hit")) for case in cases)
        with st.expander("Separate development benchmark"):
            st.metric("Expected passage in top three", f"{hits / len(cases):.0%}")
            st.caption(f"{hits} of {len(cases)} saved {issue} test questions. This is not a score for your case or the generated answer. Open Testing results for the test evidence.")
    except (OSError, ValueError, KeyError, TypeError):
        pass


def show_guided() -> None:
    st.session_state.setdefault("guided_step", 0)
    step = st.session_state["guided_step"]
    st.markdown('<div class="eyebrow">YOUR GUIDED LEGAL WORKSPACE</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-title">One step <span>at a time.</span></div>', unsafe_allow_html=True)
    st.caption("Your journey: describe the problem → review details → add documents → explore guidance → prepare your draft.")
    st.progress((step + 1) / 5, text=f"Step {step + 1} of 5")

    if step == 0:
        st.subheader(gt("1. Tell us what happened"))
        st.caption("You can type your problem or record it and review the transcript. Karnataka is the current source scope.")
        issue = st.selectbox(gt("What kind of problem is it?"), ISSUES, format_func=gt, index=None,
                             placeholder="Choose the closest category", key="issue_type", persist_state="session")
        st.caption("Consumer covers purchases and services. Choose only if a category fits; other issues are not supported yet. Sources currently cover Karnataka.")
        situation = None
        if issue:
            situation = st.selectbox(gt("Which situation is closest?"), SITUATIONS[issue], format_func=gt, index=None,
                                     placeholder="Choose one, or leave this blank", key=f"guided_situation_{DOMAINS[issue]}",
                                     persist_state="session")
        if "guided_pending_transcript" in st.session_state:
            transcript = st.session_state.pop("guided_pending_transcript")
            st.session_state["guided_problem"] = transcript
            for key, value in spoken_case_details(transcript).items():
                if not st.session_state.get(key):
                    st.session_state[key] = value
            st.session_state["guided_details_notice"] = True
        problem = st.text_area(gt("Describe your problem"), key="guided_problem", height=140,
                               placeholder="For example: I paid for headphones, but they were not delivered.", persist_state="session")
        if st.button("Fill empty details from my description", key="guided_fill_details"):
            for key, value in spoken_case_details(problem).items():
                if not st.session_state.get(key):
                    st.session_state[key] = value
            st.session_state["guided_details_notice"] = True
            st.rerun()
        if st.session_state.pop("guided_details_notice", False):
            st.info("Suggested details were filled where recognized. Please check and edit them before continuing.")
        suggestion = suggest_issue(problem)
        if suggestion and suggestion != issue:
            st.info(f"Your description suggests {suggestion}. Check your choice above.")
        audio = st.audio_input(gt("Or record your problem"), key="guided_audio")
        st.caption("Pressing Transcribe sends the recording to Google's speech-recognition service. Check the transcript before continuing.")
        if audio and st.button("Transcribe recording", key="guided_transcribe"):
            try:
                st.session_state["guided_pending_transcript"] = transcribe_audio(audio, st.session_state.get("app_language", "English"))
                st.rerun()
            except sr.UnknownValueError:
                st.error("The recording could not be understood. Please try again or type your problem.")
            except (sr.RequestError, OSError, ValueError):
                st.error("Transcription is unavailable. Check your connection or type your problem.")
            except Exception:
                st.error("The recording could not be processed. Please try again or type your problem.")
        st.markdown("#### Add the facts you know")
        st.caption("These fields are optional and can be changed during review.")
        name_col, party_col = st.columns(2)
        with name_col:
            name = st.text_input(gt("Your name"), key="guided_name", persist_state="session")
        with party_col:
            opponent = st.text_input(gt("Seller, company or other party"), key="guided_opponent", persist_state="session")
        date_col, amount_col = st.columns(2)
        with date_col:
            date = st.text_input(gt("When did it happen?"), placeholder="For example: 15 November 2026", key="guided_date", persist_state="session")
        with amount_col:
            amount = st.text_input(gt("Amount involved, if any"), placeholder="For example: ₹2,500", key="guided_amount", persist_state="session")
        resolution = st.selectbox(gt("What outcome would you like?"), OUTCOMES, format_func=gt, index=None,
                                  placeholder="Choose an outcome (optional)", key="guided_resolution", persist_state="session")
        if resolution == "Other (type your own)":
            resolution = st.text_input("Tell us what outcome you want", key="guided_custom_resolution", persist_state="session")
        if st.button(gt("Review my problem →"), key="guided_review", width="stretch"):
            if not issue:
                st.warning("Choose the closest problem category before continuing.")
            elif len(problem.strip()) < 3:
                st.warning("Please describe your problem before continuing.")
            else:
                case = {"issue": issue, "situation": situation or "", "problem": problem.strip(), "name": name.strip(), "opponent": opponent.strip(),
                        "date": date.strip(), "amount": amount.strip(), "resolution": (resolution or "").strip()}
                if case != st.session_state.get("guided_case"):
                    st.session_state.pop("guided_result", None)
                    st.session_state.pop("guided_analysis_consent", None)
                    st.session_state.pop("guided_speech_review", None)
                    st.session_state.pop("guided_deadline_trigger", None)
                    st.session_state.pop("guided_deadline_confirmed", None)
                    st.session_state.pop("guided_use_documents", None)
                    st.session_state.pop("guided_document_facts", None)
                    st.session_state.pop("guided_document_pages", None)
                    st.session_state.pop("guided_evidence", None)
                st.session_state["guided_case"] = case
                _move(1)

    elif step == 1:
        case = st.session_state["guided_case"]
        st.subheader(gt("2. Review your problem"))
        st.write(case["problem"])
        for label, key in (("Issue", "issue"), ("Situation", "situation"), ("Your name", "name"), ("Other party", "opponent"),
                           ("Date", "date"), ("Amount", "amount"), ("Desired outcome", "resolution")):
            st.write(f"**{label}:** {case.get(key) or 'Not provided'}")
        st.caption("These are your statements, not independently verified facts.")
        left, right = st.columns(2)
        if left.button("← Edit", key="guided_edit"):
            _move(0)
        if right.button("Confirm and add documents →", key="guided_confirm_case", width="stretch"):
            _move(2)

    elif step == 2:
        st.subheader(gt("3. Add documents, if you have them"))
        st.caption("Upload a document, extract its text, identify and confirm the facts, then select the checkbox below to include them. Documents are optional.")
        show_documents(include_deadline_guard=False)
        evidence = st.session_state.get("confirmed_evidence", [])
        use_documents = st.checkbox("Use the currently confirmed document facts in this case", key="guided_use_documents", disabled=not bool(evidence))
        selected = evidence if use_documents else []
        for prompt in missing_evidence_prompts(st.session_state["guided_case"], selected):
            st.info(prompt)
        for warning in compare_case(st.session_state["guided_case"], selected):
            st.text(warning)
        if evidence:
            st.caption(f"{len(evidence)} confirmed fact(s) are available. Select the checkbox to include them.")
        left, right = st.columns(2)
        if left.button("← Back", key="guided_back_review"):
            _move(1)
        if right.button("Continue to guidance →", key="guided_to_analysis", width="stretch"):
            st.session_state["guided_evidence"] = copy.deepcopy(evidence if use_documents else [])
            st.session_state["guided_document_facts"] = copy.deepcopy(st.session_state.get("confirmed_facts", {}) if use_documents else {})
            current_document = st.session_state.get("document_review_id")
            confirmed_documents = st.session_state.get("confirmed_documents", {})
            selected_pages = (st.session_state.get("document_pages", [])
                              if use_documents and current_document in confirmed_documents else [])
            st.session_state["guided_document_pages"] = copy.deepcopy(selected_pages)
            st.session_state.pop("guided_result", None)
            _move(3)

    elif step == 3:
        case = st.session_state["guided_case"]
        st.subheader(gt("4. Explore what to do next"))
        st.caption("Review sources and possible time limits here. Analysis is optional; you can still prepare a draft without sending information to the service.")
        st.write("Your problem and any selected document facts can be used to find relevant indexed sources and prepare a reviewable answer.")
        st.caption("The problem and selected facts will be sent to the configured Groq service when you choose Analyze. Do not include sensitive information you do not want to share with it.")
        consent = st.checkbox("I agree to send this case information for analysis", key="guided_analysis_consent")
        language = st.session_state.get("app_language", "English")
        back_translate = False
        if language in {"Hindi", "Kannada"}:
            back_translate = st.checkbox("Back-translate the answer for my review", key="guided_back_translate",
                                         help="This makes another request to the language-model provider. It does not certify legal meaning.")
        if st.button(gt("Analyze my case"), key="guided_analyze", width="stretch"):
            if not consent:
                st.warning("Please confirm before sending the case for analysis.")
            else:
                st.session_state.pop("guided_speech_review", None)
                facts = copy.deepcopy(st.session_state.get("guided_document_facts", {}))
                facts["User-provided case details"] = [f"{key}: {case[key]}" for key in ("situation", "name", "opponent", "date", "amount", "resolution") if case.get(key)]
                question = (case["problem"] + "\nExplain potentially relevant information and practical next steps using only the sources provided. "
                            "State what is missing and do not invent deadlines, required documents, or legal conclusions.")
                try:
                    with st.status("Preparing the local source index…", expanded=True) as status:
                        preview = st.empty()
                        st.session_state["guided_result"] = ask_rag(question, language, facts, DOMAINS[case["issue"]], back_translate,
                                                                    on_progress=answer_progress(status, preview))
                        st.session_state["guided_result_language"] = language
                        st.session_state["guided_result_back_translate"] = back_translate
                        preview.empty()
                        status.update(label="Answer ready for review", state="complete", expanded=False)
                except RuntimeError as exc:
                    st.session_state.pop("guided_result", None)
                    st.error(str(exc))
        result = st.session_state.get("guided_result")
        if result and st.session_state.get("guided_result_language") != st.session_state.get("app_language", "English"):
            st.info("Language changed. Analyze again to get an answer in the selected language.")
            result = None
        if result:
            if back_translate != st.session_state.get("guided_result_back_translate", False):
                st.info("Analyze again to apply the changed back-translation choice.")
            answer_col, sources_col = st.columns(2, wrap=False)
            with answer_col:
                st.markdown("#### Information and possible next steps")
                st.write(result.get("answer", "No answer returned."))
                st.caption("Generated information for review, not legal advice. Citation markers do not prove each claim.")
                st.caption("Speech uses your browser or device voice service.")
                read_answer(result.get("answer", ""), st.session_state.get("app_language", "English"), key="guided_speech")
                show_back_translation(result)
            with sources_col:
                st.markdown("#### Sources to check")
                st.caption("Indexed text can be a summary. Open the original source to verify it.")
                for index, citation in enumerate(result.get("citations", []), 1):
                    st.write(f"**Source {index}: {citation.get('label', 'Official source')}**")
                    kind = citation.get("text_kind", "unknown")
                    st.caption({"summary": "Indexed text: summary, not a quotation.", "extracted": "Indexed text: extracted from a PDF; check the original page.", "unknown": "Indexed text type is unknown; check the original source."}.get(kind, "Indexed text type is unknown; check the original source."))
                    st.write(citation.get("text", ""))
                    st.link_button("Open source", citation["url"], key=f"guided_source_{index}")
                if not result.get("citations"):
                    st.info("No matching source was returned.")
            for item in result.get("missing_information", []):
                st.info(item)
            _show_accuracy(result, case["issue"])
            st.markdown("#### Documents you may want to gather")
            st.caption("Suggestions for review, not a determination of legally required documents.")
            for item in DOCUMENT_HINTS[case["issue"]]:
                st.write(f"- {item}")
        show_deadline_panel(case["issue"], st.session_state.get("guided_document_facts", {}), "guided_",
                            document_pages_override=st.session_state.get("guided_document_pages", []))
        left, right = st.columns(2)
        if left.button("← Back to documents", key="guided_back_documents"):
            _move(2)
        if right.button(gt("Prepare a complaint draft →"), key="guided_to_draft", width="stretch"):
            if "guided_draft" not in st.session_state:
                st.session_state["guided_draft"] = make_draft(case, st.session_state.get("guided_evidence", []))
                st.session_state["guided_draft_context"] = copy.deepcopy((case, st.session_state.get("guided_evidence", [])))
            _move(4)

    elif step == 4:
        st.subheader(gt("5. Review your complaint draft"))
        st.caption("Your draft includes your case details and any confirmed document facts you selected in step 3.")
        st.caption("This is an editable preparation draft, not an official form. Check the facts and the appropriate authority before using it.")
        current = (st.session_state["guided_case"], st.session_state.get("guided_evidence", []))
        if st.session_state.get("guided_draft_context") != current:
            st.warning("The case or selected documents changed after this draft was created. Your earlier draft is preserved.")
            if st.button("Replace draft with current case details", key="guided_refresh_draft"):
                st.session_state["guided_draft"] = make_draft(*current)
                st.session_state["guided_draft_context"] = copy.deepcopy(current)
        st.text_area("Edit the draft", key="guided_draft", height=380)
        st.download_button("Download draft", st.session_state["guided_draft"], file_name="complaint_draft.txt", mime="text/plain", width="stretch")
        st.download_button("Download Word document (.docx)", draft_docx(st.session_state["guided_draft"]), file_name="complaint_draft.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", width="stretch")
        draft_case, draft_evidence = st.session_state.get("guided_draft_context", current)
        show_submission_guidance(draft_case.get("issue"), draft_evidence)
        st.caption("You decide whether and how to submit. The app does not file complaints.")
        if st.button("← Back to analysis", key="guided_back_analysis"):
            _move(3)
