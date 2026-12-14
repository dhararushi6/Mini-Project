import streamlit as st
import copy
from frontend.components.submission import show_submission_guidance
from frontend.services.form_worksheet import build_worksheet
from frontend.services.draft_export import draft_docx


COMPLAINT_TRANSLATIONS = {
    "English": {
        "eyebrow": "LEGAL DOCUMENT GENERATION • DRAFTING WORKSPACE",
        "title": "Your case.",
        "highlight": "Your voice.",
        "description": "Turn confirmed facts into a structured complaint draft that you can review and edit.",
        "connected": "Confirmed document facts connected successfully.",
        "no_facts": "No confirmed document facts found. You can still prepare a complaint manually.",
        "details": "Complaint details",
        "complainant": "Complainant name",
        "respondent": "Complaint against",
        "subject": "Subject of complaint",
        "subject_hint": "e.g. Defective product and refund not provided",
        "incident": "Describe what happened",
        "incident_hint": "Explain the incident, what went wrong, when it happened, and how the other party responded...",
        "date": "Date of incident",
        "date_hint": "e.g. 15 November 2026",
        "amount": "Amount claimed (₹)",
        "amount_hint": "e.g. 25,000",
        "category": "Complaint category",
        "categories": [
            "Consumer grievance",
            "Service deficiency",
            "Payment or refund dispute",
            "Other"
        ],
        "relief": "What resolution are you seeking?",
        "reliefs": [
            "Full refund",
            "Product replacement",
            "Repair",
            "Compensation",
            "Apology",
            "Other"
        ],
        "document_info": "Information from your document",
        "dates": "Important dates:",
        "amounts": "Monetary amounts:",
        "emails": "Email addresses:",
        "phones": "Phone numbers:",
        "generate": "Generate complaint draft →",
        "missing_complainant": "Please enter the complainant name.",
        "missing_respondent": "Please enter the respondent name.",
        "missing_subject": "Please enter a complaint subject.",
        "missing_incident": "Please describe what happened.",
        "no_relief": "No specific resolution selected.",
        "not_specified": "Not specified",
        "authority": "The Appropriate Authority",
        "respected": "Respected Sir/Madam,",
        "opening": "wish to bring to your attention a grievance concerning",
        "category_label": "Complaint category:",
        "relief_label": "Relief requested:",
        "date_label": "Date of incident:",
        "amount_label": "Amount claimed:",
        "grievance": "Details of the grievance:",
        "confirmed": "Information extracted from the document and confirmed by the user:",
        "closing": "I request the appropriate authority to examine this matter and take necessary action in accordance with applicable law.",
        "thankyou": "Thank you.",
        "faithfully": "Yours faithfully,",
        "editor": "Draft editor",
        "review": "Review and edit the generated draft before using it.",
        "edit": "Edit your complaint",
        "download": "Download complaint draft ↓",
        "disclaimer": "This is an editable draft, not a legally verified complaint. Check all facts and applicable legal provisions before use.",
        "no_confirmed": "No confirmed document facts were available.",
        "facts_dates": "Important dates:",
        "facts_amounts": "Amounts mentioned:",
        "facts_emails": "Email addresses:",
        "facts_phones": "Phone numbers:",
    },

    "Hindi": {
        "eyebrow": "कानूनी दस्तावेज़ निर्माण • शिकायत प्रारूप",
        "title": "आपका मामला।",
        "highlight": "आपकी आवाज़।",
        "description": "पुष्टि किए गए तथ्यों से शिकायत का प्रारूप तैयार करें, जिसकी आप समीक्षा और संपादन कर सकते हैं।",
        "connected": "दस्तावेज़ से पुष्टि किए गए तथ्य सफलतापूर्वक जोड़ दिए गए हैं।",
        "no_facts": "दस्तावेज़ से कोई पुष्टि किए गए तथ्य नहीं मिले। आप स्वयं भी शिकायत तैयार कर सकते हैं।",
        "details": "शिकायत का विवरण",
        "complainant": "शिकायतकर्ता का नाम",
        "respondent": "किसके विरुद्ध शिकायत है",
        "subject": "शिकायत का विषय",
        "subject_hint": "उदाहरण: खराब उत्पाद और रिफंड न मिलना",
        "incident": "घटना का विवरण दें",
        "incident_hint": "बताएं कि क्या हुआ, समस्या कब हुई और दूसरे पक्ष ने क्या जवाब दिया...",
        "date": "घटना की तारीख",
        "date_hint": "उदाहरण: 15 नवंबर 2026",
        "amount": "दावा की गई राशि (₹)",
        "amount_hint": "उदाहरण: 25,000",
        "category": "शिकायत की श्रेणी",
        "categories": [
            "उपभोक्ता शिकायत",
            "सेवा में कमी",
            "भुगतान या रिफंड विवाद",
            "अन्य"
        ],
        "relief": "आप क्या समाधान चाहते हैं?",
        "reliefs": [
            "पूरी राशि वापस",
            "उत्पाद बदलना",
            "मरम्मत",
            "मुआवज़ा",
            "माफ़ी",
            "अन्य"
        ],
        "document_info": "आपके दस्तावेज़ से प्राप्त जानकारी",
        "dates": "महत्वपूर्ण तारीखें:",
        "amounts": "धनराशि:",
        "emails": "ईमेल पते:",
        "phones": "फ़ोन नंबर:",
        "generate": "शिकायत का मसौदा तैयार करें →",
        "missing_complainant": "कृपया शिकायतकर्ता का नाम दर्ज करें।",
        "missing_respondent": "कृपया प्रतिवादी का नाम दर्ज करें।",
        "missing_subject": "कृपया शिकायत का विषय दर्ज करें।",
        "missing_incident": "कृपया घटना का विवरण दें।",
        "no_relief": "कोई विशेष समाधान नहीं चुना गया।",
        "not_specified": "निर्दिष्ट नहीं",
        "authority": "संबंधित प्राधिकारी",
        "respected": "महोदय/महोदया,",
        "opening": "मैं आपके संज्ञान में एक शिकायत लाना चाहता/चाहती हूँ, जो संबंधित है",
        "category_label": "शिकायत की श्रेणी:",
        "relief_label": "मांगा गया समाधान:",
        "date_label": "घटना की तारीख:",
        "amount_label": "दावा की गई राशि:",
        "grievance": "शिकायत का विवरण:",
        "confirmed": "दस्तावेज़ से निकाली गई और उपयोगकर्ता द्वारा पुष्टि की गई जानकारी:",
        "closing": "मेरा अनुरोध है कि संबंधित प्राधिकारी इस मामले की जांच करें और लागू कानून के अनुसार आवश्यक कार्रवाई करें।",
        "thankyou": "धन्यवाद।",
        "faithfully": "भवदीय,",
        "editor": "शिकायत प्रारूप संपादक",
        "review": "उपयोग करने से पहले तैयार किए गए प्रारूप की समीक्षा और संपादन करें।",
        "edit": "अपनी शिकायत संपादित करें",
        "download": "शिकायत का मसौदा डाउनलोड करें ↓",
        "disclaimer": "यह संपादन योग्य प्रारूप है, कानूनी रूप से सत्यापित शिकायत नहीं। उपयोग से पहले सभी तथ्यों और लागू कानूनी प्रावधानों की जांच करें।",
        "no_confirmed": "कोई पुष्टि किए गए दस्तावेज़ तथ्य उपलब्ध नहीं थे।",
        "facts_dates": "महत्वपूर्ण तारीखें:",
        "facts_amounts": "उल्लेखित धनराशि:",
        "facts_emails": "ईमेल पते:",
        "facts_phones": "फ़ोन नंबर:",
    },

    "Kannada": {
        "eyebrow": "ಕಾನೂನು ದಾಖಲೆ ರಚನೆ • ಕರಡು ಕಾರ್ಯಕ್ಷೇತ್ರ",
        "title": "ನಿಮ್ಮ ಪ್ರಕರಣ.",
        "highlight": "ನಿಮ್ಮ ಧ್ವನಿ.",
        "description": "ದೃಢೀಕರಿಸಿದ ಅಂಶಗಳ ಆಧಾರದ ಮೇಲೆ ನೀವು ಪರಿಶೀಲಿಸಿ ಸಂಪಾದಿಸಬಹುದಾದ ದೂರು ಕರಡನ್ನು ಸಿದ್ಧಪಡಿಸಿ.",
        "connected": "ದಾಖಲೆಯಿಂದ ದೃಢೀಕರಿಸಿದ ಅಂಶಗಳನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಸಂಪರ್ಕಿಸಲಾಗಿದೆ.",
        "no_facts": "ದೃಢೀಕರಿಸಿದ ದಾಖಲೆ ಅಂಶಗಳು ಕಂಡುಬಂದಿಲ್ಲ. ನೀವು ಕೈಯಾರೆ ದೂರು ಸಿದ್ಧಪಡಿಸಬಹುದು.",
        "details": "ದೂರಿನ ವಿವರಗಳು",
        "complainant": "ದೂರುದಾರರ ಹೆಸರು",
        "respondent": "ಯಾರ ವಿರುದ್ಧ ದೂರು",
        "subject": "ದೂರಿನ ವಿಷಯ",
        "subject_hint": "ಉದಾ: ದೋಷಯುಕ್ತ ಉತ್ಪನ್ನ ಮತ್ತು ಹಣ ಮರುಪಾವತಿ ಮಾಡದಿರುವುದು",
        "incident": "ಏನಾಯಿತು ಎಂಬುದನ್ನು ವಿವರಿಸಿ",
        "incident_hint": "ಘಟನೆ, ಸಮಸ್ಯೆ ಸಂಭವಿಸಿದ ಸಮಯ ಮತ್ತು ಇತರ ವ್ಯಕ್ತಿಯ ಪ್ರತಿಕ್ರಿಯೆಯನ್ನು ವಿವರಿಸಿ...",
        "date": "ಘಟನೆಯ ದಿನಾಂಕ",
        "date_hint": "ಉದಾ: 15 ನವೆಂಬರ್ 2026",
        "amount": "ಕೋರಿರುವ ಮೊತ್ತ (₹)",
        "amount_hint": "ಉದಾ: 25,000",
        "category": "ದೂರಿನ ವರ್ಗ",
        "categories": [
            "ಗ್ರಾಹಕರ ದೂರು",
            "ಸೇವೆಯಲ್ಲಿನ ಕೊರತೆ",
            "ಪಾವತಿ ಅಥವಾ ಮರುಪಾವತಿ ವಿವಾದ",
            "ಇತರೆ"
        ],
        "relief": "ನೀವು ಯಾವ ಪರಿಹಾರವನ್ನು ಬಯಸುತ್ತೀರಿ?",
        "reliefs": [
            "ಪೂರ್ಣ ಹಣ ಮರುಪಾವತಿ",
            "ಉತ್ಪನ್ನ ಬದಲಾವಣೆ",
            "ದುರಸ್ತಿ",
            "ಪರಿಹಾರ ಧನ",
            "ಕ್ಷಮೆಯಾಚನೆ",
            "ಇತರೆ"
        ],
        "document_info": "ನಿಮ್ಮ ದಾಖಲೆಯಿಂದ ಪಡೆದ ಮಾಹಿತಿ",
        "dates": "ಪ್ರಮುಖ ದಿನಾಂಕಗಳು:",
        "amounts": "ಹಣದ ಮೊತ್ತಗಳು:",
        "emails": "ಇಮೇಲ್ ವಿಳಾಸಗಳು:",
        "phones": "ಫೋನ್ ಸಂಖ್ಯೆಗಳು:",
        "generate": "ದೂರು ಕರಡನ್ನು ರಚಿಸಿ →",
        "missing_complainant": "ದಯವಿಟ್ಟು ದೂರುದಾರರ ಹೆಸರನ್ನು ನಮೂದಿಸಿ.",
        "missing_respondent": "ದಯವಿಟ್ಟು ಪ್ರತಿವಾದಿಯ ಹೆಸರನ್ನು ನಮೂದಿಸಿ.",
        "missing_subject": "ದಯವಿಟ್ಟು ದೂರಿನ ವಿಷಯವನ್ನು ನಮೂದಿಸಿ.",
        "missing_incident": "ದಯವಿಟ್ಟು ಘಟನೆಯನ್ನು ವಿವರಿಸಿ.",
        "no_relief": "ಯಾವುದೇ ನಿರ್ದಿಷ್ಟ ಪರಿಹಾರವನ್ನು ಆಯ್ಕೆ ಮಾಡಿಲ್ಲ.",
        "not_specified": "ನಿರ್ದಿಷ್ಟಪಡಿಸಿಲ್ಲ",
        "authority": "ಸಂಬಂಧಿತ ಪ್ರಾಧಿಕಾರ",
        "respected": "ಮಾನ್ಯರೇ,",
        "opening": "ನಿಮ್ಮ ಗಮನಕ್ಕೆ ಈ ದೂರನ್ನು ತರಲು ಬಯಸುತ್ತೇನೆ. ಈ ದೂರು ಸಂಬಂಧಿಸಿದೆ",
        "category_label": "ದೂರಿನ ವರ್ಗ:",
        "relief_label": "ಕೋರಿರುವ ಪರಿಹಾರ:",
        "date_label": "ಘಟನೆಯ ದಿನಾಂಕ:",
        "amount_label": "ಕೋರಿರುವ ಮೊತ್ತ:",
        "grievance": "ದೂರಿನ ವಿವರಗಳು:",
        "confirmed": "ದಾಖಲೆಯಿಂದ ಹೊರತೆಗೆದು ಬಳಕೆದಾರರಿಂದ ದೃಢೀಕರಿಸಿದ ಮಾಹಿತಿ:",
        "closing": "ಸಂಬಂಧಿತ ಪ್ರಾಧಿಕಾರವು ಈ ವಿಷಯವನ್ನು ಪರಿಶೀಲಿಸಿ ಅನ್ವಯಿಸುವ ಕಾನೂನಿನ ಪ್ರಕಾರ ಅಗತ್ಯ ಕ್ರಮ ಕೈಗೊಳ್ಳಬೇಕೆಂದು ವಿನಂತಿಸುತ್ತೇನೆ.",
        "thankyou": "ಧನ್ಯವಾದಗಳು.",
        "faithfully": "ವಂದನೆಗಳೊಂದಿಗೆ,",
        "editor": "ಕರಡು ಸಂಪಾದಕ",
        "review": "ಬಳಸುವ ಮೊದಲು ಸಿದ್ಧಪಡಿಸಿದ ಕರಡನ್ನು ಪರಿಶೀಲಿಸಿ ಮತ್ತು ಸಂಪಾದಿಸಿ.",
        "edit": "ನಿಮ್ಮ ದೂರನ್ನು ಸಂಪಾದಿಸಿ",
        "download": "ದೂರು ಕರಡನ್ನು ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ ↓",
        "disclaimer": "ಇದು ಸಂಪಾದಿಸಬಹುದಾದ ಕರಡು ಮಾತ್ರ; ಕಾನೂನುಬದ್ಧವಾಗಿ ಪರಿಶೀಲಿಸಿದ ದೂರು ಅಲ್ಲ. ಬಳಸುವ ಮೊದಲು ಎಲ್ಲಾ ಅಂಶಗಳು ಮತ್ತು ಅನ್ವಯಿಸುವ ಕಾನೂನು ನಿಯಮಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
        "no_confirmed": "ದೃಢೀಕರಿಸಿದ ದಾಖಲೆ ಅಂಶಗಳು ಲಭ್ಯವಿರಲಿಲ್ಲ.",
        "facts_dates": "ಪ್ರಮುಖ ದಿನಾಂಕಗಳು:",
        "facts_amounts": "ಉಲ್ಲೇಖಿಸಿದ ಮೊತ್ತಗಳು:",
        "facts_emails": "ಇಮೇಲ್ ವಿಳಾಸಗಳು:",
        "facts_phones": "ಫೋನ್ ಸಂಖ್ಯೆಗಳು:",
    }
}


def show_complaint():

    language = st.session_state.get("app_language", "English")

    t = COMPLAINT_TRANSLATIONS.get(
        language,
        COMPLAINT_TRANSLATIONS["English"]
    )

    confirmed_facts = st.session_state.get("confirmed_facts", {})
    confirmed_evidence = st.session_state.get("confirmed_evidence", [])
    issue_type = st.session_state.get("issue_type", "Consumer")

    names = confirmed_facts.get("names", [])
    complainants = confirmed_facts.get("complainants", [])
    respondents = confirmed_facts.get("respondents", [])
    dates = confirmed_facts.get("dates", [])
    amounts = confirmed_facts.get("amounts", [])
    emails = confirmed_facts.get("emails", [])
    phones = confirmed_facts.get("phone_numbers", [])

    # Show detected dates and remind the user to verify deadlines.
    # Detected dates are not automatically legal deadlines.
    if dates:
        st.warning(
            "Dates were found in your document. "
            "Please verify any legal deadlines with an official source "
            "or qualified legal professional."
        )

        st.markdown("**Dates detected in your document:**")

        for date in dates:
            st.write(f"- {date}")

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

    if confirmed_facts:
        st.success(t["connected"])
    else:
        st.info(t["no_facts"])

    st.info(f"Selected path: {issue_type}. This is a general preparation draft, not a completed official form. Confirm the right forum and current form before filing.")
    if issue_type == "Homebuyer / builder":
        st.caption("Gather the project name and registration details, agreement, payments, promised possession date and correspondence.")
        st.link_button("Karnataka RERA", "https://rera.karnataka.gov.in/")
    elif issue_type == "Tenant / rental":
        st.caption("Gather the tenancy agreement, payment and deposit records, notices and correspondence. The applicable law depends on the premises and circumstances.")
    else:
        st.caption("Gather the receipt or order, seller details, relevant dates and correspondence.")
        st.link_button("National Consumer Helpline", "https://consumerhelpline.gov.in/")
    st.link_button("Karnataka legal aid contacts", "https://karnataka.nalsa.gov.in/district-legal-services-authority/")

    st.markdown(f"### {t['details']}")

    additional_details = {}
    form_choice = None
    worksheet_values = {}
    if issue_type == "Homebuyer / builder":
        additional_details["Project name"] = st.text_input("Project name", key="draft_project_name")
        additional_details["Project registration number"] = st.text_input("Project registration number, if known", key="draft_project_registration")
        form_choice = st.selectbox("2017 rules worksheet to prepare", ["Not sure", "N", "O"], key="rera_form_choice",
                                   help="This does not determine which authority or current form applies.")
        st.caption("The 2017 rules list Form N for an Authority complaint and Form O for an adjudicating-officer application. Confirm the current procedure and appropriate choice with Karnataka RERA or a qualified professional.")
        st.link_button("Karnataka government listing of 2017 RERA rules", "https://channapatna.tpa.gov.in/en/government-notifications")
        if form_choice in {"N", "O"}:
            st.caption("Enter only information you know. Blank fields remain marked for review; the app will not sign or make declarations for you.")
            worksheet_values["complainant_address"] = st.text_area("Your address", key="rera_complainant_address")
            worksheet_values["complainant_service_address"] = st.text_input("Your address for notices", key="rera_complainant_service")
            worksheet_values["respondent_address"] = st.text_area("Respondent address", key="rera_respondent_address")
            worksheet_values["respondent_service_address"] = st.text_input("Respondent address for notices", key="rera_respondent_service")
            worksheet_values["jurisdiction"] = st.text_area("Jurisdiction details, if known", key="rera_jurisdiction")
            worksheet_values["interim"] = st.text_area("Interim request and reasons, if any", key="rera_interim")
            worksheet_values["pending"] = st.text_area("Related pending proceedings, if any", key="rera_pending")
            worksheet_values["documents"] = st.text_area("Documents to enclose", key="rera_documents")
    elif issue_type == "Tenant / rental":
        additional_details["Rental property address"] = st.text_input("Rental property address", key="draft_rental_address")
        additional_details["Tenancy start date"] = st.text_input("Tenancy start date, if known", key="draft_tenancy_start")

    col1, col2 = st.columns(2)

    with col1:
        complainant = st.text_input(
            t["complainant"],
            value=complainants[0] if complainants else (
                names[0] if names else ""
            ),
            key="complaint_complainant_v2"
        )

    with col2:
        respondent = st.text_input(
            t["respondent"],
            value=respondents[0] if respondents else "",
            key="complaint_respondent_v2"
        )

    subject = st.text_input(
        t["subject"],
        placeholder=t["subject_hint"],
        key="complaint_subject"
    )

    incident = st.text_area(
        t["incident"],
        placeholder=t["incident_hint"],
        height=150,
        key="complaint_incident"
    )

    incident_date = st.text_input(
        t["date"],
        placeholder=t["date_hint"],
        key="incident_date"
    )

    amount_claimed = st.text_input(
        t["amount"],
        placeholder=t["amount_hint"],
        key="amount_claimed"
    )

    category_options = t["categories"] if issue_type == "Consumer" else (
        ["Builder delay", "Project or agreement issue", "Other homebuyer issue"]
        if issue_type == "Homebuyer / builder" else
        ["Deposit", "Repairs", "Notice or other rental issue"]
    )
    category = st.selectbox(
        t["category"],
        category_options,
        key="complaint_category"
    )

    relief = st.multiselect(
        t["relief"],
        t["reliefs"],
        key="complaint_relief"
    )

    if confirmed_facts:

        st.markdown("---")
        st.markdown(f"### {t['document_info']}")

        if dates:
            st.write(f"**{t['dates']}**", ", ".join(dates))

        if amounts:
            st.write(f"**{t['amounts']}**", ", ".join(amounts))

        if emails:
            st.write(f"**{t['emails']}**", ", ".join(emails))

        if phones:
            st.write(f"**{t['phones']}**", ", ".join(phones))

    st.markdown("---")

    if st.button(t["generate"], width="stretch"):

        if not complainant.strip():
            st.warning(t["missing_complainant"])

        elif not respondent.strip():
            st.warning(t["missing_respondent"])

        elif not subject.strip():
            st.warning(t["missing_subject"])

        elif not incident.strip():
            st.warning(t["missing_incident"])

        else:

            relief_text = (
                ", ".join(relief)
                if relief
                else t["no_relief"]
            )

            incident_date_text = (
                incident_date.strip()
                if incident_date.strip()
                else t["not_specified"]
            )

            amount_claimed_text = (
                f"₹{amount_claimed.strip()}"
                if amount_claimed.strip()
                else t["not_specified"]
            )

            facts_text = ""

            if dates:
                facts_text += f"\n{t['facts_dates']} " + ", ".join(dates)

            if amounts:
                facts_text += f"\n{t['facts_amounts']} " + ", ".join(amounts)

            if emails:
                facts_text += f"\n{t['facts_emails']} " + ", ".join(emails)

            if phones:
                facts_text += f"\n{t['facts_phones']} " + ", ".join(phones)

            if not facts_text:
                facts_text = "\n" + t["no_confirmed"]

            if language == "Hindi":
                generated_draft = f"""सेवा में,
{t['authority']}

विषय: {subject}

{t['respected']}

मैं, {complainant}, आपके संज्ञान में {respondent} के संबंध में एक शिकायत लाना चाहता/चाहती हूँ।

{t['category_label']} {category}

{t['relief_label']} {relief_text}

{t['date_label']} {incident_date_text}

{t['amount_label']} {amount_claimed_text}

{t['grievance']}

{incident}

{t['confirmed']}
{facts_text}

{t['closing']}

{t['thankyou']}

{t['faithfully']}
{complainant}
"""

            elif language == "Kannada":
                generated_draft = f"""ಗೆ,
{t['authority']}

ವಿಷಯ: {subject}

{t['respected']}

ನಾನು, {complainant}, {respondent} ಕುರಿತು ನಿಮ್ಮ ಗಮನಕ್ಕೆ ದೂರನ್ನು ತರಲು ಬಯಸುತ್ತೇನೆ.

{t['category_label']} {category}

{t['relief_label']} {relief_text}

{t['date_label']} {incident_date_text}

{t['amount_label']} {amount_claimed_text}

{t['grievance']}

{incident}

{t['confirmed']}
{facts_text}

{t['closing']}

{t['thankyou']}

{t['faithfully']}
{complainant}
"""

            else:
                generated_draft = f"""To,
{t['authority']}

Subject: {subject}

{t['respected']}

I, {complainant}, {t['opening']} {respondent}.

{t['category_label']} {category}

{t['relief_label']} {relief_text}

{t['date_label']} {incident_date_text}

{t['amount_label']} {amount_claimed_text}

{t['grievance']}

{incident}

{t['confirmed']}
{facts_text}

{t['closing']}

{t['thankyou']}

{t['faithfully']}
{complainant}
"""

            if confirmed_evidence:
                generated_draft += "\n\nEvidence index (user-confirmed, review before use):\n"
                for fact in confirmed_evidence:
                    location = f"page {fact['source_page']}" if fact.get("source_page") else "page not identified"
                    generated_draft += f"- {fact['field']}: {fact['value']} — {fact['filename']}, {location}; {fact['provenance']}\n"
            if additional_details:
                generated_draft += "\n\nAdditional details supplied by the user:\n"
                for label, value in additional_details.items():
                    generated_draft += f"- {label}: {value.strip() if value.strip() else '[not supplied - check if needed]'}\n"
            if form_choice in {"N", "O"}:
                worksheet_values.update({"complainant": complainant, "respondent": respondent,
                                         "facts": incident, "relief": relief_text if relief else "",
                                         "project": "; ".join(value for value in additional_details.values() if value.strip())})
                worksheet, missing = build_worksheet(form_choice, worksheet_values)
                generated_draft += "\n\n" + worksheet
                if missing:
                    st.warning("Worksheet items to review: " + ", ".join(missing))
            generated_draft += "\nBefore submission: verify the correct authority, current form, supporting documents and any applicable time limit."
            st.session_state["complaint_draft"] = generated_draft
            st.session_state["complaint_draft_language"] = language
            st.session_state["complaint_submission_context"] = (st.session_state.get("issue_type"), copy.deepcopy(confirmed_evidence))
            st.rerun()

    if "complaint_draft" in st.session_state:

        st.markdown("---")
        st.markdown(f"### {t['editor']}")

        st.caption(t["review"])

        st.text_area(
            t["edit"],
            key="complaint_draft",
            height=400
        )

        st.download_button(
            t["download"],
            data=st.session_state["complaint_draft"],
            file_name="NyayaSetu_Complaint_Draft.txt",
            mime="text/plain",
            width="stretch"
        )
        st.download_button("Download Word document (.docx)", draft_docx(st.session_state["complaint_draft"]),
                           file_name="NyayaSetu_Complaint_Draft.docx",
                           mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", width="stretch")
        issue, evidence = st.session_state.get("complaint_submission_context", (None, []))
        show_submission_guidance(issue, evidence)

    st.caption(t["disclaimer"])
