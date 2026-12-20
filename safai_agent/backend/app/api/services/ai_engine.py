
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from difflib import SequenceMatcher
import re

from PIL import Image


# ==========================================
# 1. DATE CONVERSION
# ==========================================

def parse_complaint_date(date_value):
    """Convert date strings into timezone-aware datetime."""

    if isinstance(date_value, datetime):
        complaint_date = date_value

    elif isinstance(date_value, str):
        complaint_date = datetime.fromisoformat(
            date_value.replace("Z", "+00:00")
        )

    else:
        return None

    if complaint_date.tzinfo is None:
        complaint_date = complaint_date.replace(tzinfo=timezone.utc)

    return complaint_date


# ==========================================
# 2. KARACHI HOTSPOT DETECTION
# ==========================================

def detect_hotspots(complaints, days=7, threshold=5):
    """Identify potential sanitation hotspots in Karachi."""

    current_time = datetime.now(timezone.utc)
    cutoff_time = current_time - timedelta(days=days)

    locality_counts = {}

    for complaint in complaints:

        if complaint.get("status", "").lower() == "resolved":
            continue

        date_value = (
            complaint.get("created_at")
            or complaint.get("submitted_at")
        )

        if not date_value:
            continue

        try:
            complaint_date = parse_complaint_date(date_value)
        except (ValueError, TypeError):
            continue

        if complaint_date is None:
            continue

        if not (cutoff_time <= complaint_date <= current_time):
            continue

        location = complaint.get("location")

        if not location:
            continue

        parts = [part.strip() for part in location.split(",")]

        if len(parts) < 2:
            continue

        city = parts[-1].casefold()

        if city not in ("karachi", "karachi pakistan"):
            continue

        locality = ", ".join(parts[:-1]).strip()

        if not locality:
            continue

        locality_key = locality.casefold()

        if locality_key not in locality_counts:
            locality_counts[locality_key] = {
                "location": locality,
                "complaint_count": 0
            }

        locality_counts[locality_key]["complaint_count"] += 1

    hotspots = []

    for locality_data in locality_counts.values():

        count = locality_data["complaint_count"]

        if count >= threshold:
            hotspots.append({
                "location": locality_data["location"],
                "complaint_count": count,
                "period_days": days,
                "status": "Potential Hotspot"
            })

    hotspots.sort(
        key=lambda item: item["complaint_count"],
        reverse=True
    )

    return hotspots


# ==========================================
# 3. COMPLAINT PRIORITY INTELLIGENCE
# ==========================================

def assign_priority(complaint_data):
    """Recommend complaint priority."""

    status = complaint_data.get("status", "pending").lower()

    if status == "resolved":
        return "Resolved"

    category = complaint_data.get("category", "").lower()
    issue_type = complaint_data.get("issue_type", "").lower()
    description = complaint_data.get("description", "").lower()

    text = f"{category} {issue_type} {description}"

    date_value = (
        complaint_data.get("created_at")
        or complaint_data.get("submitted_at")
    )

    if not date_value:
        return "Needs Review"

    try:
        complaint_date = parse_complaint_date(date_value)
    except (ValueError, TypeError):
        return "Needs Review"

    if complaint_date is None:
        return "Needs Review"

    current_time = datetime.now(timezone.utc)

    if complaint_date > current_time:
        return "Needs Review"

    age_days = (
        current_time - complaint_date
    ).total_seconds() / 86400

    high_priority_keywords = [
        "large accumulation",
        "illegal dumping",
        "blocked drainage",
        "severe overflow"
    ]

    medium_priority_keywords = [
        "overflowing dustbin",
        "overflowing bin",
        "garbage accumulation"
    ]

    low_priority_keywords = [
        "small litter",
        "street cleaning",
        "scattered litter"
    ]

    if any(keyword in text for keyword in high_priority_keywords):
        return "High"

    if any(keyword in text for keyword in medium_priority_keywords):
        if age_days >= 2:
            return "High"
        return "Medium"

    if any(keyword in text for keyword in low_priority_keywords):
        if age_days >= 3:
            return "Medium"
        return "Low"

    return "Needs Review"


# ==========================================
# 4. CLIP MODEL LOADING
# ==========================================

@lru_cache(maxsize=1)
def get_clip_classifier():
    """
    Load CLIP only once.
    CPU is used automatically if CUDA is unavailable.
    """

    import torch
    from transformers import pipeline

    device = 0 if torch.cuda.is_available() else -1

    classifier = pipeline(
        task="zero-shot-image-classification",
        model="openai/clip-vit-base-patch32",
        device=device
    )

    return classifier


# ==========================================
# 5. SANITATION IMAGE CLASSIFICATION
# ==========================================

def predict_sanitation_issue(image):
    """
    Classify sanitation images using CLIP.

    Returns an issue type, similarity score,
    bin visibility and review recommendation.
    """

    if not isinstance(image, Image.Image):
        raise TypeError("Input must be a PIL Image.")

    image = image.convert("RGB")

    classifier = get_clip_classifier()

    candidate_labels = [
        "overflowing garbage from a waste container",
        "large accumulation of mixed garbage and waste",
        "small litter scattered across a street",
        "illegal dumping of garbage in an open area",
        "blocked drainage with accumulated waste",
        "clean street with no visible garbage",
        "unclear sanitation condition",
        "an image unrelated to sanitation or waste management"
    ]

    results = classifier(
        image,
        candidate_labels=candidate_labels,
        top_k=len(candidate_labels)
    )

    best_result = results[0]
    second_result = results[1]

    predicted_label = best_result["label"]
    best_score = float(best_result["score"])
    second_score = float(second_result["score"])

    score_margin = best_score - second_score

    unrelated_label = (
        "an image unrelated to sanitation or waste management"
    )

    unclear_label = "unclear sanitation condition"
    clean_label = "clean street with no visible garbage"

    # Initial review thresholds.
    # These must be tested and calibrated using real images.
    minimum_score = 0.30
    minimum_margin = 0.08

    review_required = False
    review_reason = None

    if predicted_label == unrelated_label:
        review_required = True
        review_reason = "Image may be unrelated to sanitation."

    elif predicted_label == unclear_label:
        review_required = True
        review_reason = "Sanitation condition is unclear."

    elif (
        best_score < minimum_score
        or score_margin < minimum_margin
    ):
        review_required = True
        review_reason = "Classification result is uncertain."

    # Map CLIP labels to project issue types.
    issue_mapping = {
        "overflowing garbage from a waste container":
            "Overflowing Dustbin",

        "large accumulation of mixed garbage and waste":
            "Garbage Accumulation",

        "small litter scattered across a street":
            "Street Litter",

        "illegal dumping of garbage in an open area":
            "Illegal Dumping",

        "blocked drainage with accumulated waste":
            "Blocked Drainage",

        "clean street with no visible garbage":
            "No Visible Issue",

        "unclear sanitation condition":
            "Needs Review",

        unrelated_label:
            "Unrelated Image"
    }

    issue_type = issue_mapping.get(
        predicted_label,
        "Needs Review"
    )

    bin_visibility = "Not Checked"
    bin_similarity_score = None

    # Check bin visibility only when image classification
    # is sufficiently clear and sanitation-related.
    if not review_required and predicted_label != clean_label:

        bin_candidates = [
            "a waste bin is fully visible in the image",
            "a waste bin is partially visible behind garbage",
            "a waste bin is visible but mostly covered by garbage",
            "no waste bin is visible in the image",
            "the presence of a waste bin is unclear"
        ]

        bin_results = classifier(
            image,
            candidate_labels=bin_candidates,
            top_k=len(bin_candidates)
        )

        bin_visibility = bin_results[0]["label"]
        bin_similarity_score = float(bin_results[0]["score"])

        if "unclear" in bin_visibility:
            bin_visibility = "Unclear"

    if review_required:
        issue_type = "Needs Review"

    return {
        "issue_type": issue_type,
        "predicted_label": predicted_label,
        "similarity_score": round(best_score, 4),
        "score_margin": round(score_margin, 4),
        "review_required": review_required,
        "review_reason": review_reason,
        "bin_visibility": bin_visibility,
        "bin_similarity_score": (
            round(bin_similarity_score, 4)
            if bin_similarity_score is not None
            else None
        )
    }


# ==========================================
# 6. BEFORE & AFTER CLEANING VERIFICATION
# ==========================================

def verify_cleaning(before_image, after_image):
    """
    Compare before-cleaning and after-cleaning images
    using CLIP.

    The score is an experimental visual cleanliness
    indicator, not a guaranteed measurement.
    """

    if not isinstance(before_image, Image.Image):
        raise TypeError("Before image must be a PIL Image.")

    if not isinstance(after_image, Image.Image):
        raise TypeError("After image must be a PIL Image.")

    before_image = before_image.convert("RGB")
    after_image = after_image.convert("RGB")

    classifier = get_clip_classifier()

    candidate_labels = [
        "a street covered with large amounts of garbage and waste",
        "a street with some scattered garbage and litter",
        "a clean street with no visible garbage",
        "a street with overflowing garbage bins",
        "a street with blocked drainage and accumulated waste"
    ]

    def analyze_image(image):

        results = classifier(
            image,
            candidate_labels=candidate_labels,
            top_k=len(candidate_labels)
        )

        return {
            "predicted_label": results[0]["label"],
            "similarity_score": round(
                float(results[0]["score"]), 4
            )
        }

    before_result = analyze_image(before_image)
    after_result = analyze_image(after_image)

    # These are sanitation-condition labels,
    # not calibrated cleanliness probabilities.
    before_label = before_result["predicted_label"]
    after_label = after_result["predicted_label"]

    clean_label = "a clean street with no visible garbage"
    scattered_label = "a street with some scattered garbage and litter"

    severe_labels = [
        "a street covered with large amounts of garbage and waste",
        "a street with overflowing garbage bins",
        "a street with blocked drainage and accumulated waste"
    ]

    # Experimental rule-based outcome.
    if before_label == after_label:
        if after_label == clean_label:
            status = "resolved"
            success_score = 90
        elif after_label == scattered_label:
            status = "partially_resolved"
            success_score = 60
        elif after_label in severe_labels:
            status = "inconclusive"
            success_score = 20
        else:
            status = "inconclusive"
            success_score = None

    elif after_label == clean_label:
        status = "resolved"
        success_score = 90

    elif after_label == scattered_label:
        status = "partially_resolved"
        success_score = 60

    else:
        status = "inconclusive"
        success_score = None

    return {
        "verification_status": status,
        "cleaning_success_score": success_score,
        "before_analysis": before_result,
        "after_analysis": after_result,
        "review_required": True,
        "ai_summary": (
            "Experimental visual comparison completed. "
            "Admin review is required before confirming "
            "the cleaning result."
        )
    }


# ==========================================
# 7. DUPLICATE COMPLAINT DETECTION
# ==========================================

def normalize_complaint_text(text):
    """Normalize complaint text for comparison."""

    if not text:
        return ""

    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text


def calculate_text_similarity(text1, text2):
    """Calculate similarity between two complaint descriptions."""

    text1 = normalize_complaint_text(text1)
    text2 = normalize_complaint_text(text2)

    if not text1 or not text2:
        return 0.0

    return round(
        SequenceMatcher(None, text1, text2).ratio(),
        4
    )


def detect_duplicate_complaints(
    new_complaint,
    existing_complaints,
    similarity_threshold=0.65,
    days=30
):
    """
    Find potentially duplicate complaints.

    Uses category, Karachi locality, description similarity,
    and submission date.

    Results are recommendations for admin review,
    not automatic duplicate confirmations.
    """

    duplicates = []

    new_location = new_complaint.get("location", "")
    new_category = new_complaint.get("category", "").strip().lower()

    new_description = new_complaint.get("description", "")
    new_title = new_complaint.get("title", "")

    new_text = f"{new_title} {new_description}"

    new_date_value = (
        new_complaint.get("created_at")
        or new_complaint.get("submitted_at")
    )

    if not new_location or not new_category or not new_date_value:
        return duplicates

    # Validate Karachi locality
    new_parts = [part.strip() for part in new_location.split(",")]

    if len(new_parts) < 2:
        return duplicates

    if new_parts[-1].casefold() not in ("karachi", "karachi pakistan"):
        return duplicates

    new_locality = ", ".join(new_parts[:-1]).casefold()

    try:
        new_date = parse_complaint_date(new_date_value)
    except (ValueError, TypeError):
        return duplicates

    if new_date is None:
        return duplicates

    cutoff_date = new_date - timedelta(days=days)

    for complaint in existing_complaints:

        # Ignore the same report
        if (
            new_complaint.get("id")
            and complaint.get("id") == new_complaint.get("id")
        ):
            continue

        # Ignore resolved complaints for duplicate suggestions
        if complaint.get("status", "").lower() == "resolved":
            continue

        existing_location = complaint.get("location", "")

        if not existing_location:
            continue

        existing_parts = [
            part.strip() for part in existing_location.split(",")
        ]

        if len(existing_parts) < 2:
            continue

        if existing_parts[-1].casefold() not in (
            "karachi",
            "karachi pakistan"
        ):
            continue

        existing_locality = ", ".join(
            existing_parts[:-1]
        ).casefold()

        # Same locality required
        if new_locality != existing_locality:
            continue

        existing_category = (
            complaint.get("category", "").strip().lower()
        )

        # Same category required
        if new_category != existing_category:
            continue

        existing_date_value = (
            complaint.get("created_at")
            or complaint.get("submitted_at")
        )

        try:
            existing_date = parse_complaint_date(existing_date_value)
        except (ValueError, TypeError):
            continue

        if existing_date is None:
            continue

        if not (cutoff_date <= existing_date <= new_date):
            continue

        existing_text = (
            f"{complaint.get('title', '')} "
            f"{complaint.get('description', '')}"
        )

        similarity = calculate_text_similarity(
            new_text,
            existing_text
        )

        if similarity >= similarity_threshold:

            duplicates.append({
                "report_id": complaint.get("id"),
                "title": complaint.get("title"),
                "location": existing_location,
                "category": existing_category,
                "similarity_score": similarity,
                "created_at": existing_date.isoformat(),
                "status": complaint.get("status"),
                "recommendation": "Possible Duplicate - Admin Review Required"
            })

    duplicates.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    return duplicates


# ==========================================
# 8. RECURRING COMPLAINT DETECTION
# ==========================================

def detect_recurring_complaints(
    complaints,
    days=30,
    threshold=3
):
    """
    Identify recurring sanitation problems
    in the same Karachi locality and category.

    Groups reports by locality and category.
    """

    current_time = datetime.now(timezone.utc)
    cutoff_date = current_time - timedelta(days=days)

    recurring_groups = {}

    for complaint in complaints:

        # Skip resolved complaints for active recurrence analysis
        if complaint.get("status", "").lower() == "resolved":
            continue

        location = complaint.get("location", "")

        if not location:
            continue

        parts = [part.strip() for part in location.split(",")]

        if len(parts) < 2:
            continue

        city = parts[-1].casefold()

        if city not in ("karachi", "karachi pakistan"):
            continue

        locality = ", ".join(parts[:-1]).strip()

        if not locality:
            continue

        category = complaint.get("category", "").strip()

        if not category:
            continue

        date_value = (
            complaint.get("created_at")
            or complaint.get("submitted_at")
        )

        if not date_value:
            continue

        try:
            complaint_date = parse_complaint_date(date_value)
        except (ValueError, TypeError):
            continue

        if complaint_date is None:
            continue

        if not (cutoff_date <= complaint_date <= current_time):
            continue

        # Group by locality and sanitation category
        group_key = (
            locality.casefold(),
            category.casefold()
        )

        if group_key not in recurring_groups:

            recurring_groups[group_key] = {
                "location": locality,
                "category": category,
                "complaint_count": 0,
                "report_ids": [],
                "first_reported": complaint_date,
                "last_reported": complaint_date
            }

        group = recurring_groups[group_key]

        group["complaint_count"] += 1

        if complaint.get("id"):
            group["report_ids"].append(complaint["id"])

        if complaint_date < group["first_reported"]:
            group["first_reported"] = complaint_date

        if complaint_date > group["last_reported"]:
            group["last_reported"] = complaint_date

    recurring_results = []

    for group in recurring_groups.values():

        if group["complaint_count"] >= threshold:

            recurring_results.append({
                "location": group["location"],
                "category": group["category"],
                "complaint_count": group["complaint_count"],
                "period_days": days,
                "report_ids": group["report_ids"],
                "first_reported": group["first_reported"].isoformat(),
                "last_reported": group["last_reported"].isoformat(),
                "status": "Potential Recurring Sanitation Problem",
                "recommendation": (
                    "Admin should investigate the location "
                    "and consider preventive inspection."
                )
            })

    recurring_results.sort(
        key=lambda item: item["complaint_count"],
        reverse=True
    )

    return recurring_results




