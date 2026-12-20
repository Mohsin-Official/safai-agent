
from fastapi import APIRouter, HTTPException, Query, Depends

from app.api.core.security import get_current_admin

from app.api.services.sanitation_memory_service import (
    update_sanitation_memory,
    get_sanitation_memory
)


router = APIRouter(
    prefix="/sanitation-memory",
    tags=["Sanitation Memory"],
    dependencies=[Depends(get_current_admin)]
)


# Update historical memory for a locality
@router.post("/update")
def update_memory(
    locality: str = Query(...)
):

    result = update_sanitation_memory(locality)

    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("message")
        )

    return result


# Retrieve sanitation history
@router.get("/")
def retrieve_memory(
    locality: str = Query(None)
):

    data = get_sanitation_memory(locality)

    return {
        "success": True,
        "total_records": len(data),
        "data": data
    }
