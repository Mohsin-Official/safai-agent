
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from datetime import datetime, timezone

from app.api.core.supabase import supabase
from app.api.core.security import get_current_admin
from app.api.services.ai_engine import assign_priority


class WorkOrderDecision(BaseModel):
    approval_status: str
    admin_notes: str | None = None


router = APIRouter(
    prefix="/api/work-orders",
    tags=["Autonomous Action Planner"],
    dependencies=[Depends(get_current_admin)]
)


def is_valid_karachi_locality(location: str) -> bool:

    if not location:
        return False

    parts = [
        part.strip()
        for part in location.split(",")
        if part.strip()
    ]

    return (
        len(parts) >= 2
        and parts[-1].lower() == "karachi"
    )


@router.get("/generate")
def generate_work_orders():
    """
    Generate and save recommended work orders.
    Admin approval is required before assignment.
    """

    try:
        response = (
            supabase.table("Report")
            .select("*")
            .in_("status", ["pending", "in_progress"])
            .execute()
        )

        complaints = response.data or []

        generated_orders = []
        skipped_orders = []

        priority_order = {
            "Critical": 0,
            "High": 1,
            "Medium": 2,
            "Low": 3,
            "Needs Review": 4
        }

        for complaint in complaints:

            report_id = complaint.get("id")
            location = complaint.get("location") or ""

            if not is_valid_karachi_locality(location):
                continue

            priority = assign_priority(complaint)

            if priority == "Resolved":
                continue

            if priority == "High":
                action = (
                    "Urgent field inspection and sanitation "
                    "cleaning recommended."
                )

            elif priority == "Medium":
                action = (
                    "Schedule sanitation inspection and "
                    "cleaning."
                )

            elif priority == "Low":
                action = (
                    "Include this locality in the routine "
                    "cleaning schedule."
                )

            else:
                action = (
                    "Manual review required before deciding "
                    "the appropriate action."
                )

            existing_response = (
                supabase.table("WorkOrder")
                .select("id,approval_status")
                .eq("report_id", report_id)
                .in_("approval_status", ["pending", "approved"])
                .limit(1)
                .execute()
            )

            existing_orders = existing_response.data or []

            if existing_orders:
                skipped_orders.append({
                    "report_id": report_id,
                    "reason": "An active work order already exists."
                })
                continue

            order_data = {
                "report_id": report_id,
                "title": complaint.get("title"),
                "category": complaint.get("category") or "Other",
                "location": location,
                "priority": priority,
                "recommended_action": action,
                "approval_status": "pending",
                "assigned_status": "not_assigned"
            }

            insert_response = (
                supabase.table("WorkOrder")
                .insert(order_data)
                .execute()
            )

            saved_order = (
                insert_response.data[0]
                if insert_response.data
                else None
            )

            if saved_order:
                generated_orders.append({
                    **saved_order,
                    "requires_admin_approval": True
                })

        generated_orders.sort(
            key=lambda item: priority_order.get(
                item["priority"], 5
            )
        )

        return {
            "success": True,
            "total_work_orders": len(generated_orders),
            "skipped_existing": len(skipped_orders),
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "message": (
                "Work order recommendations saved successfully. "
                "Admin approval is required before assignment."
            ),
            "data": generated_orders,
            "skipped": skipped_orders
        }

    except Exception as error:
        print("Work order generation error:", error)

        raise HTTPException(
            status_code=500,
            detail="Failed to generate and save work orders."
        )


@router.get("/")
def get_work_orders():

    try:
        response = (
            supabase.table("WorkOrder")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )

        return {
            "success": True,
            "total_work_orders": len(response.data or []),
            "data": response.data or []
        }

    except Exception as error:
        print("Work order retrieval error:", error)

        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve work orders."
        )


@router.patch("/{work_order_id}/decision")
def decide_work_order(
    work_order_id: str,
    decision: WorkOrderDecision
):

    try:
        if decision.approval_status not in ["approved", "rejected"]:
            raise HTTPException(
                status_code=400,
                detail="Approval status must be approved or rejected."
            )

        existing_response = (
            supabase.table("WorkOrder")
            .select("*")
            .eq("id", work_order_id)
            .limit(1)
            .execute()
        )

        existing_orders = existing_response.data or []

        if not existing_orders:
            raise HTTPException(
                status_code=404,
                detail="Work order not found."
            )

        existing_order = existing_orders[0]

        if existing_order.get("approval_status") != "pending":
            raise HTTPException(
                status_code=400,
                detail="This work order has already been reviewed."
            )

        update_response = (
            supabase.table("WorkOrder")
            .update({
                "approval_status": decision.approval_status,
                "admin_notes": decision.admin_notes
            })
            .eq("id", work_order_id)
            .execute()
        )

        if not update_response.data:
            raise HTTPException(
                status_code=500,
                detail="Could not update work order."
            )

        return {
            "success": True,
            "message": (
                "Work order approved successfully."
                if decision.approval_status == "approved"
                else "Work order rejected successfully."
            ),
            "data": update_response.data[0]
        }

    except HTTPException:
        raise

    except Exception as error:
        print("Work order decision error:", error)

        raise HTTPException(
            status_code=500,
            detail="Failed to process work order decision."
        )
