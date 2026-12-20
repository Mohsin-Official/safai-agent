
from fastapi import APIRouter, HTTPException

from app.api.core.supabase import supabase


router = APIRouter(
    prefix="/tracking",
    tags=["Complaint Tracking"]
)


@router.get("/{report_id}")
def track_complaint(report_id: str):

    try:
        response = (
            supabase
            .table("Report")
            .select(
                "id, title, category, location, status, created_at"
            )
            .eq("id", report_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Complaint not found"
            )

        return {
            "success": True,
            "message": "Complaint found",
            "data": response.data[0]
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve complaint information."
        )
