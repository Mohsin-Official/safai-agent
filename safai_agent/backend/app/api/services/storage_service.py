
import uuid
from pathlib import Path

from app.api.core.supabase import supabase


BUCKET_NAME = "complaint-images"


def upload_complaint_image(file, content_type: str):

    file_extension = Path(file.filename).suffix.lower()

    file_name = f"{uuid.uuid4()}{file_extension}"

    file_path = f"complaints/{file_name}"

    file_content = file.file.read()

    supabase.storage.from_(BUCKET_NAME).upload(
        path=file_path,
        file=file_content,
        file_options={
            "content-type": content_type
        }
    )

    return {
        "image_url": file_path
    }