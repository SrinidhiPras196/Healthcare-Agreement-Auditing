import os
import streamlit as st
import sys

sys.path.append("src")

from extract_referral import extract_referral_data
from extract_invoice import extract_invoice_data
from audit import run_audit
from chatbot import chatbot

st.set_page_config(
    page_title="Healthcare Agreement Auditor",
    page_icon="🏥",
    layout="wide"
)
#smtg session/data maintain?
if "results" not in st.session_state:
    st.session_state.results = None

if "referral_data" not in st.session_state:
    st.session_state.referral_data = None

if "invoice_data" not in st.session_state:
    st.session_state.invoice_data = None


st.title("🏥 Healthcare Agreement Auditing System")

st.markdown("---")
# Main Dashboard Layout


st.subheader("Upload Documents")

col1, col2 = st.columns(2)

with col1:
    referral_file = st.file_uploader(
        "Referral PDF",
        type=["pdf"],
        key="referral"
    )

with col2:
    invoice_file = st.file_uploader(
        "Invoice PDF",
        type=["pdf"],
        key="invoice"
    )

st.markdown("---")

os.makedirs("data", exist_ok=True)

if referral_file:
    with open("data/referral.pdf", "wb") as f:
        f.write(referral_file.getbuffer())

    st.success(f"Referral uploaded: {referral_file.name}")

if invoice_file:
    with open("data/bill.pdf", "wb") as f:
        f.write(invoice_file.getbuffer())

    st.success(f"Invoice uploaded: {invoice_file.name}")

st.markdown("---")
st.subheader("👤 Patient Information")

if st.session_state.referral_data:

    data = st.session_state.referral_data

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):

            st.markdown("### Patient Details")

            st.write(f"**Name:** {data['patient_name']}")
            st.write(f"**Gender:** {data['gender']}")
            st.write(f"**DOB:** {data['dob']}")
            st.write(f"**Phone:** {data['phone']}")
            st.write(f"**Address:** {data['address']}")

    with col2:
        with st.container(border=True):

            st.markdown("### Referral Details")

            st.write(f"**Hospital:** {data['hospital_name']}")
            st.write(f"**Doctor:** {data['doctor']}")
            st.write(f"**Laboratory:** {data['lab']}")
            st.write(f"**Test:** {data['test']}")
            st.write(f"**Date:** {data['date']}")


st.markdown("---")

if st.button("🚀 Run Audit", use_container_width=True):

    if referral_file is None:
        st.error("Please upload the Referral PDF.")
        st.stop()

    if invoice_file is None:
        st.error("Please upload the Invoice PDF.")
        st.stop()

    with st.spinner("Extracting information and running audit..."):

        # Save uploaded PDFs
        with open("data/referral.pdf", "wb") as f:
            f.write(referral_file.getbuffer())

        with open("data/bill.pdf", "wb") as f:
            f.write(invoice_file.getbuffer())

        # Backend Pipeline
        referral_data = extract_referral_data()
        st.session_state.referral_data = referral_data
        invoice_data = extract_invoice_data()
        st.session_state.invoice_data = invoice_data
        st.session_state.results = run_audit()
        

    st.success("Audit Completed Successfully!")
    

if st.session_state.results is not None:

    st.markdown("---")
    st.subheader("📋 Audit Results")

    for result in st.session_state.results:

        if result["status"] == "PASS":
            st.success(
                f"Check {result['check_no']}: {result['check']}"
            )
        else:
            st.error(
                f"Check {result['check_no']}: {result['check']}"
            )

        st.write(f"**Reason:** {result['reason']}")

        if result["chunk_id"]:
            st.caption(f"Relevant Clause: {result['chunk_id']}")

        st.divider()


st.markdown("---")
st.subheader("💬 Agreement Chatbot")

question = st.text_input(
    "Ask a question about the agreement or audit"
)

ask = st.button(
    "Ask AI",
    use_container_width=True
)

if ask:

    if st.session_state.results is None:

        st.warning("Please run the audit first.")

    elif question.strip() == "":

        st.warning("Please enter a question.")

    else:

        with st.spinner("Thinking..."):

            answer = chatbot(question)

        st.success(answer)