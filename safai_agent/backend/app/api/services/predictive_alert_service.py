from datetime import datetime, timedelta, timezone
from collections import defaultdict

from app.api.core.supabase import supabase


def generate_predictive_alerts():
    """
    Analyze the last 30 days of Karachi complaints
    and generate rule-based sanitation risk alerts.
    """

    try:
        cutoff_date = (
            datetime.now(timezone.utc) - timedelta(days=30)
        ).isoformat()

        response = (
            supabase.table("Report")
            .select("*")
            .gte("created_at", cutoff_date)
            .execute()
        )

        complaints = response.data or []

        grouped_complaints = defaultdict(list)

        # Group complaints by locality and category
        for complaint in complaints:

            location = complaint.get("location") or ""

            parts = [
                part.strip()
                for part in location.split(",")
                if part.strip()
            ]

            if len(parts) < 2:
                continue

            if parts[-1].lower() != "karachi":
                continue

            locality = ", ".join(parts[:-1])

            category = complaint.get("category") or "Other"

            key = (locality.lower(), category.lower())

            grouped_complaints[key].append(complaint)

        generated_alerts = []

        for key, records in grouped_complaints.items():

            locality = records[0].get("location")
            category = records[0].get("category") or "Other"

            total_count = len(records)

            unresolved_count = sum(
                1 for report in records
                if report.get("status") in ["pending", "in_progress"]
            )

            if total_count < 2:
                continue

            # Calculate risk level
            if total_count >= 5 and unresolved_count >= 3:
                risk_level = "High"

            elif total_count >= 3 or unresolved_count >= 2:
                risk_level = "Medium"

            else:
                risk_level = "Low"

            # Preventive recommendation
            if category == "Blocked Drainage":
                action = (
                    "Recommend drainage inspection and preventive "
                    "maintenance."
                )

            elif category == "Garbage Accumulation":
                action = (
                    "Recommend waste collection inspection and "
                    "a preventive cleaning schedule."
                )

            elif category == "Overflowing Dustbin":
                action = (
                    "Recommend checking bin capacity and collection "
                    "frequency."
                )

            else:
                action = (
                    "Recommend a field inspection to assess "
                    "recurring sanitation conditions."
                )

            evidence = (
                f"{total_count} complaints recorded in the last "
                f"30 days, including {unresolved_count} unresolved "
                f"complaints."
            )

            # Check for an existing alert
            existing_response = (
                supabase.table("PredictiveAlert")
                .select("id")
                .eq("locality", locality)
                .eq("issue_category", category)
                .eq("alert_status", "active")
                .limit(1)
                .execute()
            )

            if existing_response.data:
                continue

            alert_data = {
                "locality": locality,
                "issue_category": category,
                "risk_level": risk_level,
                "complaint_count": total_count,
                "evidence": evidence,
                "recommended_action": action,
                "alert_status": "active"
            }

            insert_response = (
                supabase.table("PredictiveAlert")
                .insert(alert_data)
                .execute()
            )

            if insert_response.data:
                generated_alerts.extend(insert_response.data)

        return {
            "success": True,
            "total_alerts_generated": len(generated_alerts),
            "analysis_period": "Last 30 days",
            "data": generated_alerts
        }

    except Exception as error:
        print("Predictive alert generation error:", error)

        return {
            "success": False,
            "message": "Failed to generate predictive alerts."
        }


def get_predictive_alerts():
    """
    Retrieve saved predictive sanitation alerts.
    """

    try:
        response = (
            supabase.table("PredictiveAlert")
            .select("*")
            .order("generated_at", desc=True)
            .execute()
        )

        return {
            "success": True,
            "total_alerts": len(response.data or []),
            "data": response.data or []
        }

    except Exception as error:
        print("Predictive alert retrieval error:", error)

        return {
            "success": False,
            "message": "Failed to retrieve predictive alerts."
        }