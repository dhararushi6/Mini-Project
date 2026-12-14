"""Reviewable filing options, not a jurisdiction or filing determination."""
import streamlit as st


def show_submission_guidance(issue, evidence):
    st.subheader("Where to submit and what to attach")
    if issue == "Consumer":
        st.write("Consider first contacting the seller or service provider. For a consumer grievance, the National Consumer Helpline offers a pre-litigation route. A consumer commission complaint is a separate option; check the appropriate commission and its current requirements.")
        st.link_button("National Consumer Helpline", "https://consumerhelpline.gov.in/public/about", key="submission_nch")
        st.link_button("Consumer commission filing: e-Jagriti", "https://e-jagriti.gov.in/", key="submission_jagriti")
        documents = ["Receipt or order confirmation", "Proof of payment", "Messages about delivery, cancellation or refund", "Relevant product, delivery or service evidence"]
    elif issue == "Homebuyer / builder":
        st.write("Consider contacting the builder. For a qualifying real-estate project dispute, check whether the Karnataka Real Estate Regulatory Authority or another forum is appropriate for your request.")
        documents = ["Allotment letter and sale agreement", "Payment receipts and account statements", "Promised possession dates and project details", "Correspondence or notices sent to the builder"]
    elif issue == "Tenant / rental":
        st.write("Consider contacting the landlord or other party. The appropriate rent authority, court or other route depends on the property and dispute; seek local advice before filing.")
        documents = ["Rental agreement and any renewal", "Rent and security-deposit receipts", "Notices and correspondence", "Relevant photographs or repair records"]
    else:
        st.info("Choose an issue type to see possible submission routes and supporting documents.")
        documents = []
    st.link_button("Explore legal aid (NALSA)", "https://nalsa.gov.in/legal-aid/", key="submission_legal_aid")
    if documents:
        st.markdown("**Documents to consider attaching**")
        for document in documents:
            st.write(f"- {document}")
    names = list(dict.fromkeys(item.get("filename", "") for item in evidence if item.get("filename")))
    if names:
        st.markdown("**Documents with facts selected for this draft**")
        for name in names:
            st.write(f"- {name}")
        st.caption("These files are not attached automatically. Obtain copies and attach the relevant files yourself when submitting.")
    else:
        st.caption("No confirmed document facts were selected for this draft. You can still gather and attach relevant copies yourself.")
    st.caption("These are suggestions, not a complete required-document list. Confirm the recipient, jurisdiction, current forms, fees, deadlines and attachments with the relevant authority. This app does not submit the complaint.")
