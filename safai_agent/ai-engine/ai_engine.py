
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
