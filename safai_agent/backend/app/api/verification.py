
from io import BytesIO

from fastapi import APIRouter, UploadFile, File, HTTPException
from PIL import Image, UnidentifiedImageError
from starlette.concurrency import run_in_threadpool

from app.api.core.supabase import supabase
from app.api.services.storage_service import (
    upload_complaint_image,
    BUCKET_NAME
)
from app.api.services.ai_engine import verify_cleaning


router = APIRouter(
    prefix="/verification",
    tags=["AI Cleaning Verification"]
)


@router.post("/{report_id}")
async def submit_cleaning_verification(
    report_id: str,
    file: UploadFile = File(...)
):

    # 1. Validate image type
    allowed_types = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG and WEBP images are allowed."
        )

    # 2. Read and validate uploaded image
    image_bytes = await file.read()

    if len(image_bytes) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="Image size must not exceed 5 MB."
        )

    try:
        after_image = Image.open(
            BytesIO(image_bytes)
        ).convert("RGB")

    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is not a valid image."
        )

    # 3. Retrieve original complaint
    try:
        response = (
            supabase.table("Report")
            .select("id, image_url")
            .eq("id", report_id)
            .execute()
        )

        if not response.data:
            raise HTTPException(
                status_code=404,
                detail="Complaint not found."
            )

        report = response.data[0]

        before_image_path = report.get("image_url")

        if not before_image_path:
            raise HTTPException(
                status_code=400,
                detail="Original complaint has no before-cleaning image."
            )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve original complaint."
        )

    # 4. Download original image from Supabase Storage
    try:
        before_image_bytes = (
            supabase.storage
            .from_(BUCKET_NAME)
            .download(before_image_path)
        )

        before_image = Image.open(
            BytesIO(before_image_bytes)
        ).convert("RGB")

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve original complaint image."
        )

    # 5. Run AI cleaning verification
    try:
        analysis = await run_in_threadpool(
            verify_cleaning,
            before_image,
            after_image
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="AI cleaning verification failed."
        )

    # 6. Upload after-cleaning image
    try:
        await file.seek(0)

        upload_result = upload_complaint_image(
            file,
            file.content_type
        )

        after_image_path = upload_result["image_url"]

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Could not upload after-cleaning image."
        )

    # 7. Save verification result in Supabase
    verification_data = {
        "report_id": report_id,
        "after_image_url": after_image_path,
        "verification_status": analysis["verification_status"],
        "cleaning_success_score": analysis["cleaning_success_score"],
        "ai_summary": analysis["ai_summary"],
        "before_analysis": analysis["before_analysis"],
        "after_analysis": analysis["after_analysis"],
        "review_required": True,
        "admin_decision": "pending"
    }

    try:
        saved_result = (
            supabase.table("CleaningVerification")
            .insert(verification_data)
            .execute()
        )

        return {
            "success": True,
            "message": "Cleaning verification completed. Admin review required.",
            "data": saved_result.data,
            "ai_analysis": analysis
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="AI analysis completed, but verification record could not be saved."
        )
