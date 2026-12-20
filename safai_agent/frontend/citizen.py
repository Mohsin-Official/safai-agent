
import streamlit as st
import requests

API_BASE_URL = "https://spirited-flexibility-production-4f6b1312.up.railway.app"


KARACHI_AREAS = [
    "Gulshan-e-Iqbal",
    "Gulistan-e-Jauhar",
    "North Nazimabad",
    "Nazimabad",
    "Saddar",
    "Clifton",
    "DHA",
    "Malir",
    "Korangi",
    "Landhi",
    "Orangi Town",
    "Lyari",
    "SITE",
    "Shah Faisal Town",
    "New Karachi",
    "Keamari",
    "Other"
]


def show_complaint_form():

    st.markdown(
        '<div class="section">📝 Submit a Cleanliness Complaint</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Help improve your community by reporting cleanliness issues. "
        "Provide accurate information so the concerned team can investigate."
    )

    with st.form("complaint_form"):

        title = st.text_input(
            "Complaint Title",
            placeholder="e.g. Garbage near main road"
        )

        description = st.text_area(
            "Describe the Issue",
            placeholder="Explain the cleanliness problem..."
        )

        category = st.selectbox(
            "Complaint Category",
            [
                "Garbage Accumulation",
                "Illegal Dumping",
                "Overflowing Dustbin",
                "Blocked Drainage",
                "Street Cleaning",
                "Other"
            ]
        )

        st.markdown("### 📍 Location Details")

        st.markdown(
    """
    <div style="
        color: #000000;
        font-size: 18px;
        font-weight: 700;
        margin-bottom: 8px;
    ">
        City: Karachi
    </div>
    """,
    unsafe_allow_html=True
)

        selected_area = st.selectbox(
            "Select Your Local Area",
            KARACHI_AREAS
        )

        custom_area = ""

        if selected_area == "Other":
            custom_area = st.text_input(
                "Enter Your Local Area",
                placeholder="e.g. Gulzar-e-Hijri"
            )

        latitude = st.text_input(
            "Latitude (Optional)",
            placeholder="Enter latitude"
        )

        longitude = st.text_input(
            "Longitude (Optional)",
            placeholder="Enter longitude"
        )

        uploaded_file = st.file_uploader(
            "Upload Complaint Image (Optional)",
            type=["jpg", "jpeg", "png", "webp"]
        )

        st.caption("Maximum image size: 5 MlocalB")

        submitted = st.form_submit_button(
            "Submit Complaint",
            use_container_width=True
        )

    if submitted:

        if not title.strip():
            st.error("Please enter a complaint title.")

        elif not description.strip():
            st.error("Please describe the cleanliness issue.")

        elif selected_area == "Other" and not custom_area.strip():
            st.error("Please enter your local area.")

        elif uploaded_file and uploaded_file.size > 5 * 1024 * 1024:
            st.error("Image size must not exceed 5 MB.")

        else:

            area = (
                custom_area.strip()
                if selected_area == "Other"
                else selected_area
            )

            location = f"{area}, Karachi"

            payload = {
                "title": title.strip(),
                "description": description.strip(),
                "category": category,
                "location": location
            }

            try:

                if latitude.strip():
                    payload["latitude"] = float(latitude.strip())

                if longitude.strip():
                    payload["longitude"] = float(longitude.strip())

            except ValueError:
                st.error("Latitude and longitude must be valid numbers.")
                return

            files = None

            if uploaded_file:
                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type
                    )
                }

            try:

                response = requests.post(
                    f"{API_BASE_URL}/api/reports/",
                    data=payload,
                    files=files,
                    timeout=120
                )

                if response.status_code in [200, 201]:

                    result = response.json()

                    st.success("Complaint submitted successfully!")

                    report_data = result.get("data", [])

                    if isinstance(report_data, list) and report_data:
                        report = report_data[0]
                    elif isinstance(report_data, dict):
                        report = report_data
                    else:
                        report = {}

                    if report.get("id"):
                        st.write("**Report ID:**")
                        st.code(report["id"])

                    st.write("**Title:**", report.get("title", title))
                    st.write("**Location:**", report.get("location", location))
                    st.write("**Status:**", report.get("status", "pending"))

                    ai_analysis = result.get("ai_analysis")

                    if ai_analysis:
                        st.markdown("### 🤖 AI Image Analysis")

                        st.write(
                            "**Detected Issue:**",
                            ai_analysis.get("issue_type", "Needs Review")
                        )

                        st.write(
                            "**Review Required:**",
                            "Yes" if ai_analysis.get("review_required") else "No"
                        )

                        if ai_analysis.get("review_reason"):
                            st.info(ai_analysis["review_reason"])

                else:
                    st.error(
                        f"Submission failed: {response.text}"
                    )

            except requests.exceptions.ConnectionError:
                st.error(
                    "Could not connect to the backend. "
                    "Please make sure FastAPI is running."
                )

            except requests.exceptions.Timeout:
                st.error(
                    "The request took too long. Please try again."
                )

            except Exception as e:
                st.error(f"An unexpected error occurred: {str(e)}")
