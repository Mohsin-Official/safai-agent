
from pydantic import BaseModel, Field
from typing import Optional


class ReportCreate(BaseModel):

    title: str = Field(..., min_length=3)
    description: str = Field(..., min_length=5)
    category: str

    location: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
