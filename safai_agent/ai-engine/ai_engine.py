
import torch
from transformers import pipeline

# Load CLIP model
device = 0 if torch.cuda.is_available() else -1

classifier = pipeline(
    "zero-shot-image-classification",
    model="openai/clip-vit-base-patch32",
    device=device
)

# Issue categories
candidate_labels = [
    "overflowing garbage from a waste container",
    "large accumulation of mixed garbage and waste",
    "small litter scattered across a street",
    "clean street with no visible garbage",
    "unclear sanitation condition",
    "an image unrelated to sanitation or waste management"
]

# Bin visibility categories
bin_candidates = [
    "a waste bin is fully visible in the image",
    "a waste bin is partially visible behind garbage",
    "a waste bin is visible but mostly covered by garbage",
    "no waste bin is visible in the image",
    "the presence of a waste bin is unclear"
]


def predict_sanitation_issue(image):

    image = image.convert("RGB")

    # Classify sanitation issue
    results = classifier(
        image,
        candidate_labels=candidate_labels
    )

    best_result = results[0]

    # Handle unrelated images
    if best_result["label"] == candidate_labels[-1]:
        return {
            "issue_type": "unrelated_image",
            "similarity_score": round(best_result["score"], 4),
            "bin_visibility": "not_applicable",
            "bin_visibility_similarity": None
        }

    # Check bin visibility
    bin_results = classifier(
        image,
        candidate_labels=bin_candidates
    )

    best_bin = bin_results[0]

    # Return structured result
    return {
        "issue_type": best_result["label"],
        "similarity_score": round(best_result["score"], 4),
        "bin_visibility": best_bin["label"],
        "bin_visibility_similarity": round(best_bin["score"], 4)
    }

from datetime import datetime, timezone

def assign_priority(complaint_data):

    issue_type = complaint_data["issue_type"]
    submitted_at = complaint_data["submitted_at"]
    status = complaint_data["status"]

    if status == "resolved":
        return "Resolved"

    current_time = datetime.now(timezone.utc)

    complaint_time = datetime.fromisoformat(
        submitted_at.replace("Z", "+00:00")
    )

    age_days = (
        current_time - complaint_time
    ).total_seconds() / 86400

    if "large accumulation" in issue_type and age_days >= 2:
        return "High"

    elif "large accumulation" in issue_type:
        return "Medium"

    elif age_days >= 3:
        return "High"

    else:
        return "Low"

from datetime import timedelta

def detect_hotspots(complaints, days=7, threshold=5):

    current_time = datetime.now(timezone.utc)
    cutoff_time = current_time - timedelta(days=days)

    zones = ["Malir", "Korangi", "Orangi"]

    zone_counts = {zone: 0 for zone in zones}

    for complaint in complaints:

        if complaint["status"] == "resolved":
            continue

        complaint_time = datetime.fromisoformat(
            complaint["submitted_at"].replace("Z", "+00:00")
        )

        if complaint_time >= cutoff_time:
            location = complaint["location"]

            if location in zone_counts:
                zone_counts[location] += 1

    hotspots = []

    for zone, count in zone_counts.items():

        if count >= threshold:
            hotspots.append({
                "location": zone,
                "complaint_count": count,
                "period_days": days,
                "status": "Potential Hotspot"
            })

    return hotspots
