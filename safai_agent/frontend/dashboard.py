
import streamlit as st
import requests
import pandas as pd

API_BASE_URL = "https://spirited-flexibility-production-4f6b1312.up.railway.app"


# ==========================================
# 1. ADMIN LOGIN
# ==========================================

def show_admin_login():

    st.markdown(
        '<div class="section">🔐 Admin Login</div>',
        unsafe_allow_html=True
    )

    st.write("Please log in to access the administration dashboard.")

    with st.form("admin_login_form"):

        email = st.text_input(
            "Admin Email",
            placeholder="Enter admin email"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter password"
        )

        login_button = st.form_submit_button(
            "Login",
            use_container_width=True
        )

        if login_button:

            if not email or not password:
                st.warning("Please enter both email and password.")

            else:
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/api/auth/login",
                        json={
                            "email": email,
                            "password": password
                        },
                        timeout=15
                    )

                    if response.status_code == 200:

                        login_data = response.json()

                        st.session_state["admin_token"] = (
                            login_data["access_token"]
                        )

                        st.success("Admin login successful!")
                        st.rerun()

                    elif response.status_code in [401, 403]:
                        st.error(
                            "Invalid credentials or admin access denied."
                        )

                    else:
                        st.error(f"Login failed: {response.text}")

                except requests.exceptions.RequestException:
                    st.error(
                        "Unable to connect to backend. "
                        "Please check whether FastAPI is running."
                    )


# ==========================================
# 2. ADMIN DASHBOARD
# ==========================================

def show_admin_dashboard():

        st.markdown(
        """
        <style>
        [data-testid="stMetricLabel"] {
            color: #000000 !important;
            font-weight: 800 !important;
        }

        [data-testid="stMetricLabel"] p {
            color: #000000 !important;
            font-weight: 800 !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    token = st.session_state.get("admin_token")

    if not token:
        show_admin_login()
        return

    headers = {
        "Authorization": f"Bearer {token}"
    }

    st.markdown(
        '<div class="section">📊 Admin Dashboard</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([4, 1])

    with col1:
        st.write(
            "Monitor cleanliness complaints and manage "
            "reported community issues."
        )

    with col2:
        if st.button("Logout", use_container_width=True):
            st.session_state.pop("admin_token", None)
            st.rerun()

    # ==========================================
    # 3. DASHBOARD STATISTICS
    # ==========================================

    try:
        stats_response = requests.get(
            f"{API_BASE_URL}/api/dashboard/statistics",
            headers=headers,
            timeout=15
        )

        if stats_response.status_code == 401:
            st.session_state.pop("admin_token", None)
            st.warning("Session expired. Please log in again.")
            st.rerun()

        stats_response.raise_for_status()
        statistics = stats_response.json()["statistics"]

    except requests.exceptions.RequestException:
        st.error("Unable to load dashboard statistics.")
        return

    except (KeyError, ValueError):
        st.error("Invalid statistics response from backend.")
        return

    st.markdown("### Complaint Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Complaints", statistics["total_complaints"])
    col2.metric("Pending", statistics["pending"])
    col3.metric("In Progress", statistics["in_progress"])
    col4.metric("Resolved", statistics["resolved"])

    st.divider()

    # ==========================================
    # 4. FETCH COMPLAINTS
    # ==========================================

    st.markdown("### All Complaints")

    try:
        reports_response = requests.get(
            f"{API_BASE_URL}/api/admin/reports",
            headers=headers,
            timeout=15
        )

        if reports_response.status_code == 401:
            st.session_state.pop("admin_token", None)
            st.warning("Session expired. Please log in again.")
            st.rerun()

        reports_response.raise_for_status()
        reports = reports_response.json()["data"]

    except requests.exceptions.RequestException:
        st.error("Unable to load complaint records.")
        return

    except (KeyError, ValueError):
        st.error("Invalid complaints response from backend.")
        return

    df = pd.DataFrame(reports)

    if df.empty:
        st.info("No complaints have been submitted yet.")

    else:

        # ==========================================
        # 5. COMPLAINT TABLE
        # ==========================================

        display_columns = [
            "id",
            "title",
            "category",
            "location",
            "status",
            "created_at"
        ]

        available_columns = [
            column for column in display_columns
            if column in df.columns
        ]

        st.dataframe(
            df[available_columns],
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # ==========================================
        # 6. AI SANITATION INTELLIGENCE
        # ==========================================

        st.markdown("### 🤖 AI Sanitation Intelligence")

        ai_columns = [
            "ai_issue_type",
            "ai_predicted_label",
            "ai_similarity_score",
            "ai_score_margin",
            "ai_review_required",
            "ai_review_reason",
            "ai_bin_visibility",
            "ai_bin_similarity_score"
        ]

        for column in ai_columns:
            if column not in df.columns:
                df[column] = None

        ai_reports = df[df["ai_issue_type"].notna()]

        if ai_reports.empty:
            st.info("No AI analysis is available yet.")

        else:

            analyzed_count = len(ai_reports)

            review_count = (
                ai_reports["ai_review_required"]
                .fillna(False)
                .astype(bool)
                .sum()
            )

            clear_count = analyzed_count - review_count

            col1, col2, col3 = st.columns(3)

            col1.metric("AI Analyzed", analyzed_count)
            col2.metric("Clear Classifications", clear_count)
            col3.metric("Needs Human Review", review_count)

            st.markdown("#### AI Classification Records")

            ai_display_columns = [
                "title",
                "location",
                "ai_issue_type",
                "ai_similarity_score",
                "ai_review_required",
                "ai_bin_visibility"
            ]

            st.dataframe(
                ai_reports[ai_display_columns],
                use_container_width=True,
                hide_index=True
            )

            st.markdown("#### Detailed AI Analysis")

            ai_options = {
                f"{row['title']} ({row['id']})": index
                for index, row in ai_reports.iterrows()
            }

            selected_ai_report = st.selectbox(
                "Select a complaint to inspect AI results",
                list(ai_options.keys()),
                key="ai_report_select"
            )

            selected_row = ai_reports.loc[
                ai_options[selected_ai_report]
            ]

            col1, col2 = st.columns(2)

            col1.metric(
                "Detected Issue",
                selected_row["ai_issue_type"]
            )

            score = selected_row["ai_similarity_score"]

            col2.metric(
                "Similarity Score",
                f"{score:.4f}" if pd.notna(score) else "N/A"
            )

            st.write(
                "**Predicted Label:**",
                selected_row["ai_predicted_label"] or "N/A"
            )

            st.write(
                "**Score Margin:**",
                selected_row["ai_score_margin"]
                if pd.notna(selected_row["ai_score_margin"])
                else "N/A"
            )

            st.write(
                "**Bin Visibility:**",
                selected_row["ai_bin_visibility"] or "N/A"
            )

            st.write(
                "**Bin Similarity Score:**",
                selected_row["ai_bin_similarity_score"]
                if pd.notna(selected_row["ai_bin_similarity_score"])
                else "N/A"
            )

            review_required = selected_row["ai_review_required"]

            if pd.notna(review_required) and bool(review_required):

                st.warning("Human review is required.")

                st.write(
                    "**Review Reason:**",
                    selected_row["ai_review_reason"] or "Not specified"
                )

            else:
                st.success(
                    "AI classification did not flag this image for review."
                )

        st.divider()

        # ==========================================
        # 7. UPDATE COMPLAINT STATUS
        # ==========================================

        st.markdown("### Update Complaint Status")

        report_options = {
            f"{report['title']} ({report['id']})": report["id"]
            for report in reports
        }

        selected_report = st.selectbox(
            "Select Complaint",
            list(report_options.keys()),
            key="status_report_select"
        )

        selected_id = report_options[selected_report]

        new_status = st.selectbox(
            "Select New Status",
            ["pending", "in_progress", "resolved"],
            key="new_complaint_status"
        )

        if st.button("Update Status", use_container_width=True):

            try:
                response = requests.patch(
                    f"{API_BASE_URL}/api/admin/reports/{selected_id}/status",
                    headers=headers,
                    json={"status": new_status},
                    timeout=15
                )

                if response.status_code == 401:
                    st.session_state.pop("admin_token", None)
                    st.warning("Session expired. Please log in again.")
                    st.rerun()

                elif response.status_code == 200:
                    st.success("Complaint status updated successfully!")
                    st.rerun()

                else:
                    st.error(f"Status update failed: {response.text}")

            except requests.exceptions.RequestException:
                st.error("Unable to update complaint status.")

    st.divider()

    # ==========================================
    # 8. CLEANING VERIFICATION REVIEW
    # ==========================================

    st.markdown("### 🧹 Cleaning Verification Review")

    try:
        verification_response = requests.get(
            f"{API_BASE_URL}/api/admin/verifications",
            headers=headers,
            timeout=15
        )

        if verification_response.status_code == 401:
            st.session_state.pop("admin_token", None)
            st.warning("Session expired. Please log in again.")
            st.rerun()

        verification_response.raise_for_status()

        verifications = verification_response.json()["data"]

    except requests.exceptions.RequestException:
        st.error("Unable to load cleaning verifications.")
        return

    except (KeyError, ValueError):
        st.error("Invalid verification response from backend.")
        return

    pending_verifications = [
        item for item in verifications
        if item.get("admin_decision") == "pending"
    ]

    st.metric(
        "Pending Verifications",
        len(pending_verifications)
    )

    if not pending_verifications:
        st.info("No pending cleaning verifications.")

    else:

        for verification in pending_verifications:

            verification_id = verification["id"]

            with st.expander(
                f"Verification: {verification_id}"
            ):

                st.write(
                    "**Report ID:**",
                    verification.get("report_id", "N/A")
                )

                st.write(
                    "**AI Verification Status:**",
                    verification.get("verification_status", "N/A")
                )

                st.write(
                    "**Cleaning Success Score:**",
                    verification.get("cleaning_success_score", "N/A")
                )

                st.write(
                    "**AI Summary:**",
                    verification.get("ai_summary", "N/A")
                )

                st.write(
                    "**Admin Decision:**",
                    verification.get("admin_decision", "pending")
                )

                admin_notes = st.text_area(
                    "Admin Notes",
                    key=f"verification_notes_{verification_id}",
                    placeholder="Enter review notes (optional)"
                )

                col1, col2 = st.columns(2)

                with col1:
                    approve_button = st.button(
                        "Approve",
                        key=f"approve_{verification_id}",
                        use_container_width=True
                    )

                with col2:
                    reject_button = st.button(
                        "Reject",
                        key=f"reject_{verification_id}",
                        use_container_width=True
                    )

                if approve_button or reject_button:

                    decision = (
                        "approved" if approve_button else "rejected"
                    )

                    try:
                        decision_response = requests.patch(
                            f"{API_BASE_URL}/api/admin/verifications/{verification_id}/decision",
                            headers=headers,
                            json={
                                "admin_decision": decision,
                                "admin_notes": admin_notes
                            },
                            timeout=15
                        )

                        if decision_response.status_code == 401:
                            st.session_state.pop("admin_token", None)
                            st.warning("Session expired. Please log in again.")
                            st.rerun()

                        elif decision_response.status_code == 200:

                            st.success(
                                f"Verification {decision} successfully!"
                            )

                            st.rerun()

                        else:
                            st.error(
                                f"Decision failed: {decision_response.text}"
                            )

                    except requests.exceptions.RequestException:
                        st.error(
                            "Unable to submit verification decision."
                        )
