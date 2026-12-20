
from datetime import datetime, timezone

from app.api.core.supabase import supabase


def update_sanitation_memory(locality: str):
    """
    Update historical sanitation summary for a Karachi locality.
    """

    if not locality or "karachi" not in locality.lower():
        return {
            "success": False,
            "message": "Only Karachi localities are supported."
        }

    try:
        response = (
            supabase.table("Report")
            .select("*")
            .ilike("location", locality)
            .execute()
        )

        complaints = response.data or []

        total = len(complaints)

        # Normalize statuses to avoid case or whitespace issues
        statuses = [
            str(item.get("status") or "").strip().lower()
            for item in complaints
        ]

        resolved = statuses.count("resolved")

        pending = sum(
            1 for status in statuses
            if status in ("pending", "in_progress")
        )

        # Count complaint categories
        category_counts = {}

        for item in complaints:
            category = item.get("category") or "Other"
            category_counts[category] = (
                category_counts.get(category, 0) + 1
            )

        # Handle ties without arbitrarily choosing a category
        most_common_issue = None

        if category_counts:
            highest_count = max(category_counts.values())

            most_common_categories = [
                category
                for category, count in category_counts.items()
                if count == highest_count
            ]

            if len(most_common_categories) == 1:
                most_common_issue = most_common_categories[0]

        recurring_issue_count = sum(
            1 for count in category_counts.values()
            if count >= 3
        )

        # Latest complaint date
        dates = [
            item.get("created_at")
            for item in complaints
            if item.get("created_at")
        ]

        last_complaint_at = max(dates) if dates else None

        # Latest admin-approved cleaning verification
        report_ids = [
            item.get("id")
            for item in complaints
            if item.get("id")
        ]

        last_cleaning_at = None

        if report_ids:
            verification_response = (
                supabase.table("CleaningVerification")
                .select("created_at,report_id")
                .in_("report_id", report_ids)
                .eq("admin_decision", "approved")
                .order("created_at", desc=True)
                .limit(1)
                .execute()
            )

            verifications = verification_response.data or []

            if verifications:
                last_cleaning_at = verifications[0].get("created_at")

        # Determine sanitation status
        if total == 0:
            sanitation_status = "unknown"

        elif pending >= 5 or recurring_issue_count >= 2:
            sanitation_status = "critical"

        elif pending >= 2 or recurring_issue_count >= 1:
            sanitation_status = "needs_attention"

        elif resolved == total:
            sanitation_status = "clean"

        else:
            sanitation_status = "unknown"

        memory_data = {
            "locality": locality,
            "total_complaints": total,
            "resolved_complaints": resolved,
            "pending_complaints": pending,
            "recurring_issue_count": recurring_issue_count,
            "most_common_issue": most_common_issue,
            "last_complaint_at": last_complaint_at,
            "last_cleaning_at": last_cleaning_at,
            "sanitation_status": sanitation_status,
            "last_updated": datetime.now(timezone.utc).isoformat()
        }

        result = (
            supabase.table("SanitationMemory")
            .upsert(memory_data, on_conflict="locality")
            .execute()
        )

        return {
            "success": True,
            "message": "Sanitation memory updated successfully.",
            "data": result.data
        }

    except Exception as error:
        print("Sanitation memory error:", error)

        return {
            "success": False,
            "message": "Failed to update sanitation memory."
        }


def get_sanitation_memory(locality: str = None):

    try:
        query = (
            supabase.table("SanitationMemory")
            .select("*")
        )

        if locality:
            if "karachi" not in locality.lower():
                return []

            query = query.ilike("locality", locality)

        response = (
            query.order("last_updated", desc=True)
            .execute()
        )

        return response.data or []

    except Exception as error:
        print("Sanitation memory retrieval error:", error)
        return []
