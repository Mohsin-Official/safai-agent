
from io import BytesIO

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from starlette.concurrency import run_in_threadpool
from PIL import Image, UnidentifiedImageError

from app.api.services.report_service import create_report
from app.api.services.storage_service import upload_complaint_image
from app.api.services.ai_engine import predict_sanitation_issue
from app.api.services.sanitation_memory_service import update_sanitation_memory


router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)


# Submit complaint with optional image
@router.post("/")
async def submit_report(
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    location: str = Form(None),
    latitude: float = Form(None),
    longitude: float = Form(None),
    file: UploadFile = File(None)
):

    try:
        report_data = {
            "title": title,
            "description": description,
            "category": category,
            "location": location,
            "latitude": latitude,
            "longitude": longitude
        }

        ai_result = None

        # Process image if provided
        if file:

            allowed_types = [
                "image/jpeg",
                "image/png",
                "image/webp"
            ]

            if file.content_type not in allowed_types:
                raise HTTPException(
                    status_code=400,
                    detail="Only JPG, PNG, and WEBP images are allowed."
                )

            file_content = await file.read()

            if not file_content:
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded image is empty."
                )

            if len(file_content) > 5 * 1024 * 1024:
                raise HTTPException(
                    status_code=400,
                    detail="Image size must not exceed 5 MB."
                )

            # Validate image
            try:
                image = Image.open(BytesIO(file_content))
                image.load()
                image = image.convert("RGB")

            except (UnidentifiedImageError, OSError, ValueError):
                raise HTTPException(
                    status_code=400,
                    detail="The uploaded file is not a valid image."
                )

            # Run AI image classification
            try:
                ai_result = await run_in_threadpool(
                    predict_sanitation_issue,
                    image
                )

            except Exception as ai_error:
                print("AI image analysis error:", ai_error)

                # Do not lose a citizen complaint if AI fails
                ai_result = {
                    "issue_type": "Needs Review",
                    "predicted_label": None,
                    "similarity_score": None,
                    "score_margin": None,
                    "review_required": True,
                    "review_reason": "AI image analysis could not be completed.",
                    "bin_visibility": "Not Checked",
                    "bin_similarity_score": None
                }

            # Save AI results
            report_data.update({
                "ai_issue_type": ai_result["issue_type"],
                "ai_predicted_label": ai_result["predicted_label"],
                "ai_similarity_score": ai_result["similarity_score"],
                "ai_score_margin": ai_result["score_margin"],
                "ai_review_required": ai_result["review_required"],
                "ai_review_reason": ai_result["review_reason"],
                "ai_bin_visibility": ai_result["bin_visibility"],
                "ai_bin_similarity_score": ai_result["bin_similarity_score"]
            })

            # Upload original complaint image
            await file.seek(0)

            image_result = upload_complaint_image(
                file,
                file.content_type
            )

            report_data["image_url"] = image_result["image_url"]

        # Save complaint
        result = create_report(report_data)

        # Update Sanitation Memory for Karachi localities
        if location and "karachi" in location.lower():

            try:
                memory_result = await run_in_threadpool(
                    update_sanitation_memory,
                    location
                )

                if not memory_result.get("success"):
                    print("Sanitation memory update failed.")

            except Exception as memory_error:
                print("Sanitation memory error:", memory_error)

        return {
            "success": True,
            "message": "Complaint submitted successfully.",
            "data": result,
            "ai_analysis": ai_result
        }

    except HTTPException:
        raise

    except Exception as error:
        print("Report submission error:", error)

        raise HTTPException(
            status_code=500,
            detail="Failed to submit complaint. Please try again."
        )


# Upload image separately (kept for independent testing)
@router.post("/upload-image")
async def upload_report_image(file: UploadFile = File(...)):

    allowed_types = [
        "image/jpeg",
        "image/png",
        "image/webp"
    ]

    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Only JPG, PNG, and WEBP images are allowed."
        )

    file_content = await file.read()

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded image is empty."
        )

    if len(file_content) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="Image size must not exceed 5 MB."
        )

    await file.seek(0)

    try:
        result = upload_complaint_image(
            file,
            file.content_type
        )

        return {
            "success": True,
            "message": "Image uploaded successfully.",
            "data": result
        }

    except Exception as error:
        print("Image upload error:", error)

        raise HTTPException(
            status_code=500,
            detail="Image upload failed. Please try again."
        )