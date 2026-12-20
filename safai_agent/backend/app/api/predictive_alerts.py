
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from app.api.core.supabase import supabase
from app.api.core.security import get_current_admin

from app.api.services.predictive_alert_service import (
    generate_predictive_alerts,
    get_predictive_alerts
)


class AlertStatusUpdate(BaseModel):
    alert_status: str


router = APIRouter(
    prefix="/api/predictive-alerts",
    tags=["Predictive Sanitation Alerts"],
    dependencies=[Depends(get_current_admin)]
)


@router.post("/generate")
def generate_alerts():

    result = generate_predictive_alerts()

    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("message")
        )

    return result


@router.get("/")
def retrieve_alerts():

    result = get_predictive_alerts()

    if not result.get("success"):
        raise HTTPException(
            status_code=500,
            detail=result.get("message")
        )

    return result


@router.patch("/{alert_id}/status")
def update_alert_status(
    alert_id: str,
    status_update: AlertStatusUpdate
):
    """
    Allow an authenticated admin to review or close an alert.
    """

    try:
        allowed_statuses = ["active", "reviewed", "closed"]

        if status_update.alert_status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid alert status."
            )

        existing_response = (
            supabase.table("PredictiveAlert")
            .select("*")
            .eq("id", alert_id)
            .limit(1)
            .execute()
        )

        existing_alerts = existing_response.data or []

        if not existing_alerts:
            raise HTTPException(
                status_code=404,
                detail="Predictive alert not found."
            )

        update_response = (
            supabase.table("PredictiveAlert")
            .update({
                "alert_status": status_update.alert_status
            })
            .eq("id", alert_id)
            .execute()
        )

        if not update_response.data:
            raise HTTPException(
                status_code=500,
                detail="Could not update predictive alert."
            )

        return {
            "success": True,
            "message": "Predictive alert status updated successfully.",
            "data": update_response.data[0]
        }

    except HTTPException:
        raise

    except Exception as error:
        print("Alert status update error:", error)

        raise HTTPException(
            status_code=500,
            detail="Failed to update predictive alert status."
        )
