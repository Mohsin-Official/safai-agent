
from fastapi import APIRouter, HTTPException, Depends

from app.api.core.supabase import supabase
from app.api.core.security import get_current_admin


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
    dependencies=[Depends(get_current_admin)]
)


@router.get("/statistics")
def get_dashboard_statistics():

    try:
        response = (
            supabase
            .table("Report")
            .select("status")
            .execute()
        )

        reports = response.data or []

        total = len(reports)

        pending = sum(
            1 for report in reports
            if report["status"] == "pending"
        )

        in_progress = sum(
            1 for report in reports
            if report["status"] == "in_progress"
        )

        resolved = sum(
            1 for report in reports
            if report["status"] == "resolved"
        )

        return {
            "success": True,
            "statistics": {
                "total_complaints": total,
                "pending": pending,
                "in_progress": in_progress,
                "resolved": resolved
            }
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve dashboard statistics."
        )
