
from fastapi import APIRouter, HTTPException, Depends

from app.api.core.supabase import supabase
from app.api.core.security import get_current_admin

from app.api.services.ai_engine import (
    detect_duplicate_complaints,
    detect_recurring_complaints
)


router = APIRouter(
    prefix="/complaint-intelligence",
    tags=["Duplicate & Recurring Complaint Intelligence"],
    dependencies=[Depends(get_current_admin)]
)


# Detect possible duplicates for a new complaint
@router.get("/duplicates/{report_id}")
def get_duplicate_complaints(report_id: str):

    try:
        response = (
            supabase.table("Report")
            .select("*")
            .execute()
        )

        complaints = response.data or []

        new_complaint = next(
            (
                item for item in complaints
                if item.get("id") == report_id
            ),
            None
        )

        if not new_complaint:
            raise HTTPException(
                status_code=404,
                detail="Complaint not found."
            )

        duplicates = detect_duplicate_complaints(
            new_complaint,
            complaints,
            similarity_threshold=0.65,
            days=30
        )

        return {
            "success": True,
            "message": "Duplicate complaint analysis completed.",
            "report_id": report_id,
            "total_duplicates": len(duplicates),
            "data": duplicates
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Duplicate complaint analysis failed."
        )


# Detect recurring sanitation problems
@router.get("/recurring")
def get_recurring_complaints():

    try:
        response = (
            supabase.table("Report")
            .select("*")
            .execute()
        )

        complaints = response.data or []

        recurring = detect_recurring_complaints(
            complaints,
            days=30,
            threshold=3
        )

        return {
            "success": True,
            "message": "Recurring complaint analysis completed.",
            "total_recurring_problems": len(recurring),
            "data": recurring
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Recurring complaint analysis failed."
        )
