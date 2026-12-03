
import streamlit as st
from frontend.services.document_parser import extract_text
from frontend.services.fact_extractor import extract_facts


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


def show_documents():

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

    uploaded_file = st.file_uploader(
        t["upload"],
        type=["pdf", "docx", "txt"],
        help=t["help"],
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

        if st.button(t["extract"], use_container_width=True):

            try:
                extracted_text = extract_text(uploaded_file)

                st.session_state["extracted_text"] = extracted_text
                st.session_state["extracted_file_name"] = uploaded_file.name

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

        st.text_area(
            t["review"],
            value=extracted_text,
            height=300,
            key="extracted_text_preview"
        )

        st.download_button(
            t["download"],
            data=extracted_text,
            file_name="extracted_document.txt",
            mime="text/plain"
        )

        st.markdown("---")
        st.markdown(f"### {t['facts_heading']}")

        if st.button(t["identify"], use_container_width=True):
            st.session_state["extracted_facts"] = extract_facts(
                extracted_text
            )

        if st.session_state.get("extracted_facts"):

            st.markdown(f"#### {t['review_facts']}")
            st.caption(t["check"])

            edited_facts = {}

            for category, values in st.session_state["extracted_facts"].items():

                category_label = t["categories"].get(
                    category,
                    category.replace("_", " ").title()
                )

                edited_facts[category] = st.text_area(
                    category_label,
                    value=", ".join(values),
                    key=f"review_{category}"
                )

            if st.button(t["confirm"], use_container_width=True):

                st.session_state["confirmed_facts"] = {
                    category: [
                        value.strip()
                        for value in text.split(",")
                        if value.strip()
                    ]
                    for category, text in edited_facts.items()
                }

                st.success(t["saved"])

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
