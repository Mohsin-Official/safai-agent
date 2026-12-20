
from PIL import Image
from app.api.services.ai_engine import predict_sanitation_issue

image_path = "dustbin.jpg"

print("Loading sanitation image...")

try:
    image = Image.open(image_path).convert("RGB")

    print("Running CLIP classification...")

    result = predict_sanitation_issue(image)

    print("\n===== CLIP CLASSIFICATION RESULT =====")

    for key, value in result.items():
        print(f"{key}: {value}")

except Exception as error:
    print("\nCLIP TEST FAILED:")
    print(type(error).__name__, error)
