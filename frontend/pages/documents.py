
import streamlit as st
import hashlib
from frontend.services.document_parser import extract_text
from backend.app.services.document_intelligence.extractor import extract_document
from backend.app.services.document_intelligence.facts import extract_facts
from frontend.services.evidence_review import possible_conflicts, source_lines
from frontend.pages.deadlines import show_deadline_panel


DOC_TRANSLATIONS = {
    "English": {
        "eyebrow": "DOCUMENT ANALYSIS • INTELLIGENT EXTRACTION",
        "title": "Every detail,",
        "highlight": "understood.",
        "description": "Upload legal documents to extract their actual text and prepare them for analysis.",
        "workspace": "Document workspace",
        "upload": "Upload your document",
        "help": "Supported formats: PDF, DOCX and TXT",
        "added": "Document added to your workspace.",
        "filename": "FILE NAME",
        "filetype": "FILE TYPE",
        "filesize": "FILE SIZE",
        "extract": "Extract document text →",
        "extracted": "Text extracted successfully!",
        "extract_error": "Could not extract text",
        "preview_heading": "Extracted document text",
        "review": "Review extracted content",
        "download": "Download extracted text",
        "facts_heading": "◈ Identify key information",
        "identify": "Identify key facts →",
        "review_facts": "Review extracted information",
        "check": "Check these results carefully. You can edit them before confirming.",
        "confirm": "Confirm facts →",
        "saved": "Your facts have been saved for review!",
        "features": "What NyayaSetu will identify",
        "key_info": "◈ Key information",
        "key_desc": "Names, dates, monetary amounts, parties and important deadlines.",
        "obligations": "⌘ Legal obligations",
        "obligations_desc": "Clauses, responsibilities, conditions and potentially important terms.",
        "disclaimer": "Text extraction and basic pattern-based fact identification are implemented. Advanced legal analysis and clause identification require backend integration. Review all extracted information before relying on it.",
        "source": "Source",
        "unknown": "Unknown",
        "categories": {
            "names": "Names",
            "complainants": "Complainants",
            "respondents": "Respondents",
            "dates": "Dates",
            "amounts": "Amounts",
            "emails": "Emails",
            "phone_numbers": "Phone numbers",
        }
    },

    "Hindi": {
        "eyebrow": "दस्तावेज़ विश्लेषण • जानकारी निष्कर्षण",
        "title": "हर जानकारी,",
        "highlight": "समझ के साथ।",
        "description": "कानूनी दस्तावेज़ अपलोड करें, उनका टेक्स्ट निकालें और विश्लेषण के लिए तैयार करें।",
        "workspace": "दस्तावेज़ कार्यक्षेत्र",
        "upload": "अपना दस्तावेज़ अपलोड करें",
        "help": "समर्थित प्रारूप: PDF, DOCX और TXT",
        "added": "दस्तावेज़ आपके कार्यक्षेत्र में जोड़ दिया गया है।",
        "filename": "फ़ाइल का नाम",
        "filetype": "फ़ाइल का प्रकार",
        "filesize": "फ़ाइल का आकार",
        "extract": "दस्तावेज़ का टेक्स्ट निकालें →",
        "extracted": "टेक्स्ट सफलतापूर्वक निकाला गया!",
        "extract_error": "टेक्स्ट नहीं निकाला जा सका",
        "preview_heading": "निकाला गया दस्तावेज़ टेक्स्ट",
        "review": "निकाले गए टेक्स्ट की समीक्षा करें",
        "download": "निकाला गया टेक्स्ट डाउनलोड करें",
        "facts_heading": "◈ महत्वपूर्ण जानकारी पहचानें",
        "identify": "महत्वपूर्ण तथ्य पहचानें →",
        "review_facts": "निकाली गई जानकारी की समीक्षा करें",
        "check": "इन परिणामों को ध्यान से जांचें। पुष्टि करने से पहले आप इन्हें संपादित कर सकते हैं।",
        "confirm": "तथ्यों की पुष्टि करें →",
        "saved": "आपके तथ्य समीक्षा के लिए सहेज लिए गए हैं!",
        "features": "NyayaSetu क्या पहचान सकता है",
        "key_info": "◈ महत्वपूर्ण जानकारी",
        "key_desc": "नाम, तारीखें, धनराशि, संबंधित पक्ष और महत्वपूर्ण समय-सीमाएँ।",
        "obligations": "⌘ कानूनी दायित्व",
        "obligations_desc": "अनुच्छेद, जिम्मेदारियाँ, शर्तें और महत्वपूर्ण नियम।",
        "disclaimer": "टेक्स्ट निष्कर्षण और सामान्य पैटर्न-आधारित तथ्य पहचान लागू हैं। उन्नत कानूनी विश्लेषण और अनुच्छेद पहचान के लिए बैकएंड एकीकरण आवश्यक है। उपयोग करने से पहले निकाली गई जानकारी की समीक्षा करें।",
        "source": "स्रोत",
        "unknown": "अज्ञात",
        "categories": {
            "names": "नाम",
            "complainants": "शिकायतकर्ता",
            "respondents": "प्रतिवादी",
            "dates": "तारीखें",
            "amounts": "धनराशि",
            "emails": "ईमेल",
            "phone_numbers": "फ़ोन नंबर",
        }
    },

    "Kannada": {
        "eyebrow": "ದಾಖಲೆ ವಿಶ್ಲೇಷಣೆ • ಬುದ್ಧಿವಂತ ಮಾಹಿತಿ ಹೊರತೆಗೆಯುವಿಕೆ",
        "title": "ಪ್ರತಿಯೊಂದು ವಿವರ,",
        "highlight": "ಸ್ಪಷ್ಟವಾಗಿ ಅರ್ಥಮಾಡಿಕೊಳ್ಳಿ.",
        "description": "ಕಾನೂನು ದಾಖಲೆಗಳನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ, ಅವುಗಳ ಪಠ್ಯವನ್ನು ಹೊರತೆಗೆದು ವಿಶ್ಲೇಷಣೆಗೆ ಸಿದ್ಧಪಡಿಸಿ.",
        "workspace": "ದಾಖಲೆ ಕಾರ್ಯಕ್ಷೇತ್ರ",
        "upload": "ನಿಮ್ಮ ದಾಖಲೆಯನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ",
        "help": "ಬೆಂಬಲಿತ ಸ್ವರೂಪಗಳು: PDF, DOCX ಮತ್ತು TXT",
        "added": "ದಾಖಲೆಯನ್ನು ನಿಮ್ಮ ಕಾರ್ಯಕ್ಷೇತ್ರಕ್ಕೆ ಸೇರಿಸಲಾಗಿದೆ.",
        "filename": "ಫೈಲ್ ಹೆಸರು",
        "filetype": "ಫೈಲ್ ಪ್ರಕಾರ",
        "filesize": "ಫೈಲ್ ಗಾತ್ರ",
        "extract": "ದಾಖಲೆಯ ಪಠ್ಯವನ್ನು ಹೊರತೆಗೆಯಿರಿ →",
        "extracted": "ಪಠ್ಯವನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಹೊರತೆಗೆಯಲಾಗಿದೆ!",
        "extract_error": "ಪಠ್ಯವನ್ನು ಹೊರತೆಗೆಯಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ",
        "preview_heading": "ಹೊರತೆಗೆದ ದಾಖಲೆಯ ಪಠ್ಯ",
        "review": "ಹೊರತೆಗೆದ ವಿಷಯವನ್ನು ಪರಿಶೀಲಿಸಿ",
        "download": "ಹೊರತೆಗೆದ ಪಠ್ಯವನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ",
        "facts_heading": "◈ ಪ್ರಮುಖ ಮಾಹಿತಿಯನ್ನು ಗುರುತಿಸಿ",
        "identify": "ಪ್ರಮುಖ ಅಂಶಗಳನ್ನು ಗುರುತಿಸಿ →",
        "review_facts": "ಹೊರತೆಗೆದ ಮಾಹಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ",
        "check": "ಈ ಫಲಿತಾಂಶಗಳನ್ನು ಎಚ್ಚರಿಕೆಯಿಂದ ಪರಿಶೀಲಿಸಿ. ದೃಢೀಕರಿಸುವ ಮೊದಲು ಅವುಗಳನ್ನು ಸಂಪಾದಿಸಬಹುದು.",
        "confirm": "ಅಂಶಗಳನ್ನು ದೃಢೀಕರಿಸಿ →",
        "saved": "ನಿಮ್ಮ ಅಂಶಗಳನ್ನು ಪರಿಶೀಲನೆಗಾಗಿ ಉಳಿಸಲಾಗಿದೆ!",
        "features": "NyayaSetu ಗುರುತಿಸುವ ಮಾಹಿತಿ",
        "key_info": "◈ ಪ್ರಮುಖ ಮಾಹಿತಿ",
        "key_desc": "ಹೆಸರುಗಳು, ದಿನಾಂಕಗಳು, ಹಣದ ಮೊತ್ತಗಳು, ಸಂಬಂಧಿತ ವ್ಯಕ್ತಿಗಳು ಮತ್ತು ಪ್ರಮುಖ ಗಡುವುಗಳು.",
        "obligations": "⌘ ಕಾನೂನು ಬಾಧ್ಯತೆಗಳು",
        "obligations_desc": "ನಿಬಂಧನೆಗಳು, ಜವಾಬ್ದಾರಿಗಳು, ಷರತ್ತುಗಳು ಮತ್ತು ಪ್ರಮುಖ ನಿಯಮಗಳು.",
        "disclaimer": "ಪಠ್ಯ ಹೊರತೆಗೆಯುವಿಕೆ ಮತ್ತು ಮೂಲಭೂತ ಮಾದರಿ ಆಧಾರಿತ ಅಂಶಗಳ ಗುರುತಿಸುವಿಕೆ ಲಭ್ಯವಿದೆ. ಮುಂದುವರಿದ ಕಾನೂನು ವಿಶ್ಲೇಷಣೆ ಮತ್ತು ನಿಬಂಧನೆಗಳ ಗುರುತಿಸುವಿಕೆಗೆ ಬ್ಯಾಕೆಂಡ್ ಏಕೀಕರಣ ಅಗತ್ಯವಿದೆ. ಬಳಸುವ ಮೊದಲು ಹೊರತೆಗೆದ ಮಾಹಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ.",
        "source": "ಮೂಲ",
        "unknown": "ಗೊತ್ತಿಲ್ಲ",
        "categories": {
            "names": "ಹೆಸರುಗಳು",
            "complainants": "ದೂರುದಾರರು",
            "respondents": "ಪ್ರತಿವಾದಿಗಳು",
            "dates": "ದಿನಾಂಕಗಳು",
            "amounts": "ಹಣದ ಮೊತ್ತಗಳು",
            "emails": "ಇಮೇಲ್‌ಗಳು",
            "phone_numbers": "ಫೋನ್ ಸಂಖ್ಯೆಗಳು",
        }
    }
}


def show_documents(*, include_deadline_guard=True):

    language = st.session_state.get("app_language", "English")

    t = DOC_TRANSLATIONS.get(
        language,
        DOC_TRANSLATIONS["English"]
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

    st.markdown(f"### {t['workspace']}")

    ocr_options = ["eng", "hin", "kan", "eng+hin", "eng+kan"]
    default_ocr = {"English": "eng", "Hindi": "eng+hin", "Kannada": "kan"}.get(language, "eng")
    ocr_language = st.selectbox("OCR language for scans", ocr_options, index=ocr_options.index(default_ocr),
                                format_func=lambda value: {"eng": "English", "hin": "Hindi", "kan": "Kannada",
                                                           "eng+hin": "English + Hindi", "eng+kan": "English + Kannada"}[value],
                                help="Hindi and Kannada require the corresponding Tesseract language data on the server.")

    uploaded_file = st.file_uploader(
        t["upload"],
        type=["pdf", "docx", "txt", "png", "jpg", "jpeg"],
        help="PDF, DOCX, TXT, PNG or JPG. Scans need Tesseract OCR installed on the server.",
        key="legal_document"
    )

    if uploaded_file:

        st.success(t["added"])

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(f"**{t['filename']}**")
            st.write(uploaded_file.name)

        with col2:
            st.markdown(f"**{t['filetype']}**")
            st.write(uploaded_file.type or t["unknown"])

        with col3:
            st.markdown(f"**{t['filesize']}**")
            st.write(f"{uploaded_file.size / 1024:.1f} KB")

        st.write("")

        if st.button(t["extract"], width="stretch"):

            try:
                content = uploaded_file.getvalue()
                if len(content) > 15 * 1024 * 1024:
                    raise ValueError("Maximum document size is 15 MB.")
                if uploaded_file.name.lower().endswith((".pdf", ".png", ".jpg", ".jpeg")):
                    analysis = extract_document(uploaded_file.name, content, ocr_language)
                    extracted_text = analysis["text"]
                    pages = analysis["pages"]
                    for warning in analysis["warnings"]:
                        st.warning(warning)
                else:
                    extracted_text = extract_text(uploaded_file)
                    pages = [{"page_number": None, "text": extracted_text}]

                st.session_state["extracted_text"] = extracted_text
                st.session_state["extracted_file_name"] = uploaded_file.name
                st.session_state["document_pages"] = pages
                st.session_state["document_review_id"] = hashlib.sha256(content).hexdigest()[:16]
                st.session_state.pop("document_candidates", None)

                st.success(t["extracted"])

            except Exception as error:
                st.error(f"{t['extract_error']}: {error}")

    if st.session_state.get("extracted_text"):

        st.markdown("---")
        st.markdown(f"### {t['preview_heading']}")

        extracted_text = st.session_state["extracted_text"]

        st.caption(
            f"{t['source']}: "
            f"{st.session_state.get('extracted_file_name', 'Document')} "
            f"• {len(extracted_text):,} characters"
        )

        st.text_area(t["review"], value=extracted_text, height=300,
                     key=f"extracted_text_preview_{st.session_state.get('document_review_id', 'document')}",
                     disabled=True)

        st.download_button(
            t["download"],
            data=extracted_text,
            file_name="extracted_document.txt",
            mime="text/plain"
        )

        st.markdown("---")
        st.markdown(f"### {t['facts_heading']}")

        if st.button(t["identify"], width="stretch"):
            st.session_state["document_candidates"] = [fact for fact in extract_facts(
                extracted_text, st.session_state.get("document_pages", [])) if fact.get("value")]

        if st.session_state.get("document_candidates"):
            st.markdown(f"#### {t['review_facts']}")
            st.caption("Select facts to include, then edit and confirm them. Changed values are treated as your statements rather than document-verified facts.")
            reviewed = []
            review_id = st.session_state.get("document_review_id", "document")
            for index, fact in enumerate(st.session_state["document_candidates"]):
                label = fact["field"]
                selected = st.checkbox(f"Include {label}", key=f"include_{review_id}_{index}")
                value = st.text_input(label, value=fact["value"], key=f"candidate_{review_id}_{index}")
                page = fact.get("source_page")
                st.caption(f"Source page: {page if page else 'not identified'}")
                lines = source_lines(fact["value"], st.session_state.get("document_pages", []))
                for line in lines:
                    st.text(line)
                if selected and value.strip():
                    unchanged = value.strip() == fact["value"].strip()
                    inferred = label in {"Document type", "Possible issue (keyword-based)"}
                    provenance = ("inferred from document; confirmed by user" if inferred else
                                  "document candidate confirmed by user") if unchanged else "user statement"
                    reviewed.append({"field": label, "value": value.strip(),
                                     "filename": st.session_state["extracted_file_name"],
                                     "source_page": page if unchanged else None,
                                     "source_lines": lines if unchanged and not inferred else [],
                                     "provenance": provenance})
            if st.button(t["confirm"], width="stretch"):
                if not reviewed:
                    st.warning("Select at least one fact to confirm.")
                else:
                    field_map = {"Customer / complainant": "complainants", "Seller / opposite party": "respondents",
                                 "Dates mentioned": "dates", "Amount(s)": "amounts", "Total paid": "amounts",
                                 "Email": "emails", "Phone number": "phone_numbers"}
                    documents = st.session_state.get("confirmed_documents", {}).copy()
                    documents[review_id] = reviewed
                    st.session_state["confirmed_documents"] = documents
                    all_reviewed = [fact for facts in documents.values() for fact in facts]
                    grouped = {}
                    for fact in all_reviewed:
                        grouped.setdefault(field_map.get(fact["field"], fact["field"]), []).append(fact["value"])
                    st.session_state["confirmed_facts"] = grouped
                    st.session_state["confirmed_evidence"] = all_reviewed
                    st.success(t["saved"])
                    st.caption("Confirmed facts are kept in this browser session and are not automatically sent to the answer service.")

    evidence = st.session_state.get("confirmed_evidence", [])
    if evidence:
        st.subheader("Confirmed fact ledger")
        for fact in evidence:
            page = f", page {fact['source_page']}" if fact.get("source_page") else ""
            st.write(f"{fact['field']}: {fact['value']} ({fact['filename']}{page}; {fact['provenance']})")
        for warning in possible_conflicts(evidence):
            st.warning(warning)
        if st.button("Clear session facts", key="clear_session_facts"):
            for key in ("confirmed_facts", "confirmed_evidence", "confirmed_documents", "complaint_draft"):
                st.session_state.pop(key, None)
            st.rerun()

    if include_deadline_guard:
        show_deadline_panel(key_prefix="document_")

    st.write("")
    st.markdown("---")

    st.markdown(f"### {t['features']}")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            f"""
            <div class="feature-card">
                <div class="feature-title">{t["key_info"]}</div>
                <div class="feature-description">
                    {t["key_desc"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f"""
            <div class="feature-card">
                <div class="feature-title">{t["obligations"]}</div>
                <div class="feature-description">
                    {t["obligations_desc"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")
    st.caption(t["disclaimer"])
