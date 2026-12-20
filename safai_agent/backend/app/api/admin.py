
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional

from starlette.concurrency import run_in_threadpool

from app.api.core.supabase import supabase
from app.api.core.security import get_current_admin

from app.api.services.sanitation_memory_service import (
    update_sanitation_memory
)


router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(get_current_admin)]
)


class StatusUpdate(BaseModel):
    status: str


class VerificationDecision(BaseModel):
    admin_decision: str
    admin_notes: Optional[str] = None


# Get all submitted complaints
@router.get("/reports")
def get_all_reports():

    try:
        response = (
            supabase.table("Report")
            .select("*")
            .order("created_at", desc=True)
            .limit(100)
            .execute()
        )

        return {
            "success": True,
            "total": len(response.data),
            "data": response.data
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve complaints."
        )


# Update complaint status
@router.patch("/reports/{report_id}/status")
def update_report_status(
    report_id: str,
    status_data: StatusUpdate
):

    allowed_statuses = [
        "pending",
        "in_progress",
        "resolved"
    ]

    if status_data.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid status."
        )

    try:
        if status_data.status == "resolved":

            verification = (
                supabase.table("CleaningVerification")
                .select("id")
                .eq("report_id", report_id)
                .eq("admin_decision", "approved")
                .limit(1)
                .execute()
            )

            if not verification.data:
                raise HTTPException(
                    status_code=400,
                    detail="Cleaning verification must be approved before resolving this complaint."
                )

        response = (
            supabase.table("Report")
            .update({"status": status_data.status})
            .eq("id", report_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Complaint not found."
            )

        updated_report = response.data[0]
        locality = updated_report.get("location")

        if locality and "karachi" in locality.lower():

            memory_result = update_sanitation_memory(locality)

            if not memory_result.get("success"):
                print("Sanitation memory refresh failed.")

        return {
            "success": True,
            "message": "Complaint status updated successfully.",
            "data": response.data
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not update complaint status."
        )


# Get all cleaning verification records
@router.get("/verifications")
def get_all_verifications():

    try:
        response = (
            supabase.table("CleaningVerification")
            .select("*")
            .order("created_at", desc=True)
            .limit(100)
            .execute()
        )

        return {
            "success": True,
            "total": len(response.data),
            "data": response.data
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve verification records."
        )


# Approve or reject cleaning verification
@router.patch("/verifications/{verification_id}/decision")
async def review_cleaning_verification(
    verification_id: str,
    decision_data: VerificationDecision
):

    if decision_data.admin_decision not in ["approved", "rejected"]:
        raise HTTPException(
            status_code=400,
            detail="Decision must be approved or rejected."
        )

    try:
        existing = (
            supabase.table("CleaningVerification")
            .select("id, report_id")
            .eq("id", verification_id)
            .execute()
        )

        if not existing.data:
            raise HTTPException(
                status_code=404,
                detail="Verification record not found."
            )

        report_id = existing.data[0]["report_id"]

        response = (
            supabase.table("CleaningVerification")
            .update({
                "admin_decision": decision_data.admin_decision,
                "admin_notes": decision_data.admin_notes,
                "review_required": False
            })
            .eq("id", verification_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=500,
                detail="Could not save administrator decision."
            )

        if decision_data.admin_decision == "approved":

            report_response = (
                supabase.table("Report")
                .update({"status": "resolved"})
                .eq("id", report_id)
                .execute()
            )

            if not report_response.data:
                raise HTTPException(
                    status_code=500,
                    detail="Verification was saved, but complaint could not be resolved."
                )

            locality = report_response.data[0].get("location")

            if locality and "karachi" in locality.lower():

                memory_result = await run_in_threadpool(
                    update_sanitation_memory,
                    locality
                )

                if not memory_result.get("success"):
                    print("Sanitation memory refresh failed.")

        return {
            "success": True,
            "message": (
                "Cleaning verification approved and complaint resolved."
                if decision_data.admin_decision == "approved"
                else "Cleaning verification rejected. Complaint status unchanged."
            ),
            "data": response.data
        }

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not process verification decision."
        )
