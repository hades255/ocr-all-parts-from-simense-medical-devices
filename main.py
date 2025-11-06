import cv2
import json
from config import LEFT_ROI, CENTER_ROI, RIGHT_ROI, OUTPUT_PATH
from utils.image_utils import crop_image, crop_white_background
from utils.ocr_utils import ocr_detect
from utils.text_utils import structuring_text


def process_image(image_path):
    """Main pipeline to process one full image."""
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Image not found: {image_path}")

    results = {}

    # --- Left ROI ---
    left_img = crop_image(image, LEFT_ROI)
    left_text = ocr_detect(left_img)
    left_struct = structuring_text(left_text, mode="left")
    results["left"] = left_struct

    # --- Center ROI ---
    center_img = crop_image(image, CENTER_ROI)
    cropped_center = crop_white_background(center_img)
    cv2.imwrite("output/cropped_center.jpg", cropped_center)
    center_struct = structuring_text("Image extracted", mode="center")
    results["center"] = center_struct

    # --- Right ROI ---
    right_img = crop_image(image, RIGHT_ROI)
    right_text = ocr_detect(right_img)
    right_struct = structuring_text(right_text, mode="right")
    results["right"] = right_struct

    return results


if __name__ == "__main__":
    input_image = "sample.jpg"  # Path to your input image
    output = process_image(input_image)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=4, ensure_ascii=False)

    print(f"✅ Processing complete. Results saved to {OUTPUT_PATH}")
