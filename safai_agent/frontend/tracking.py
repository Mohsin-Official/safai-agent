
import streamlit as st
import requests

API_BASE_URL = "https://spirited-flexibility-production-4f6b1312.up.railway.app"


def show_tracking_page():

    st.markdown(
        '<div class="section">🔎 Track Your Complaint</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Enter your Complaint ID to check the current status "
        "of your cleanliness report."
    )

    st.markdown("""
    <div class="card">
        <h3>Complaint Status Checker</h3>
        <p>Use the Complaint ID received after submitting your report.</p>
    </div>
    """, unsafe_allow_html=True)

    complaint_id = st.text_input(
        "Enter Complaint ID",
        placeholder="Paste your complaint UUID here"
    )

    if st.button("Track Complaint", use_container_width=True):

        if not complaint_id.strip():

            st.error("Please enter your Complaint ID.")

        else:

            try:
                with st.spinner("Searching for your complaint..."):

                    response = requests.get(
                        f"{API_BASE_URL}/api/tracking/{complaint_id.strip()}",
                        timeout=15
                    )

                if response.status_code == 200:

                    result = response.json()
                    complaint = result["data"]

                    st.success("Complaint found!")

                    st.markdown("### Complaint Information")

                    st.write(f"**Complaint ID:** `{complaint['id']}`")
                    st.write(f"**Title:** {complaint['title']}")
                    st.write(f"**Description:** {complaint.get('description') or 'Not provided'}")
                    st.write(f"**Category:** {complaint['category']}")
                    st.write(f"**Location:** {complaint.get('location') or 'Not provided'}")

                    status = complaint["status"]

                    if status == "pending":
                        st.warning("Status: Pending")

                    elif status == "in_progress":
                        st.info("Status: In Progress")

                    elif status == "resolved":
                        st.success("Status: Resolved")

                    else:
                        st.write(f"**Status:** {status}")

                    st.write(
                        f"**Submitted At:** {complaint.get('created_at', 'N/A')}"
                    )

                elif response.status_code == 404:

                    st.error(
                        "Complaint not found. Please check your Complaint ID."
                    )

                else:

                    st.error(
                        f"Unable to track complaint. "
                        f"Server returned status {response.status_code}."
                    )

            except requests.exceptions.ConnectionError:

                st.error(
                    "Cannot connect to backend. "
                    "Please make sure FastAPI is running."
                )

            except requests.exceptions.Timeout:

                st.error("Request timed out. Please try again.")

            except requests.exceptions.RequestException as e:

                st.error(f"Request error: {e}")

            except (KeyError, ValueError):

                st.error(
                    "Unable to process the backend response."
                )
