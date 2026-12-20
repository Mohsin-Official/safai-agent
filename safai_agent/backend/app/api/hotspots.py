
from fastapi import APIRouter, HTTPException, Depends

from app.api.core.supabase import supabase
from app.api.core.security import get_current_admin
from app.api.services.ai_engine import detect_hotspots


router = APIRouter(
    prefix="/hotspots",
    tags=["Hotspot Intelligence"],
    dependencies=[Depends(get_current_admin)]
)


@router.get("/")
def get_hotspots():

    try:
        response = (
            supabase
            .table("Report")
            .select("*")
            .execute()
        )

        complaints = response.data or []

        hotspots = detect_hotspots(
            complaints,
            days=7,
            threshold=5
        )

        return {
            "success": True,
            "message": "Karachi hotspot analysis completed",
            "total_hotspots": len(hotspots),
            "data": hotspots
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not complete hotspot analysis."
        )
