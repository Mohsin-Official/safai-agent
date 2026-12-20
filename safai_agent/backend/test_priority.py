
from datetime import datetime, timedelta, timezone

from app.api.services.ai_engine import assign_priority

now = datetime.now(timezone.utc)

test_complaints = [
    {
        "category": "Blocked Drainage",
        "description": "Drainage is blocked",
        "status": "pending",
        "created_at": now.isoformat()
    },
    {
        "category": "Overflowing Dustbin",
        "description": "Dustbin is overflowing",
        "status": "pending",
        "created_at": now.isoformat()
    },
    {
        "category": "Street Cleaning",
        "description": "Small litter on the road",
        "status": "pending",
        "created_at": now.isoformat()
    },
    {
        "category": "Other",
        "description": "Unknown issue",
        "status": "pending",
        "created_at": now.isoformat()
    },
    {
        "category": "Blocked Drainage",
        "description": "Drainage issue",
        "status": "resolved",
        "created_at": now.isoformat()
    }
]

for index, complaint in enumerate(test_complaints, start=1):
    priority = assign_priority(complaint)

    print(f"Complaint {index}: {complaint['category']}")
    print(f"Recommended Priority: {priority}")
    print("-" * 40)
