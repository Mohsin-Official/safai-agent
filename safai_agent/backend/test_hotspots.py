
from datetime import datetime, timezone

from app.api.services.ai_engine import detect_hotspots

today = datetime.now(timezone.utc).isoformat()

sample_complaints = [
    {
        "location": "Gulshan-e-Iqbal, Karachi",
        "status": "pending",
        "created_at": today
    }
    for _ in range(5)
]

sample_complaints += [
    {
        "location": "Malir, Karachi",
        "status": "pending",
        "created_at": today
    }
    for _ in range(2)
]

sample_complaints.append({
    "location": "Model Town, Lahore",
    "status": "pending",
    "created_at": today
})

sample_complaints.append({
    "location": "Gulshan-e-Iqbal, Karachi",
    "status": "resolved",
    "created_at": today
})

result = detect_hotspots(sample_complaints)

print("HOTSPOT DETECTION RESULT:")
print(result)
