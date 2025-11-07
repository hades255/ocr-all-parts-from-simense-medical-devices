import cv2
import json
import re
from config import LEFT_ROI, CENTER_ROI, RIGHT_ROI, OUTPUT_PATH
from utils.image_utils import crop_image, crop_white_background
from utils.ocr_utils import ocr_detect
from utils.text_utils import structuring_text
from paddleocr import PaddleOCR
import numpy as np
import matplotlib.pyplot as plt
from color_block_detector import ColorBlockDetector


ocr = None
ocr = PaddleOCR(use_angle_cls=True, lang="en", use_gpu=True, show_log=False)


def show_image(title, img, cmap="gray", export=False, show=False, ocr_res=None):
    if ocr_res and len(ocr_res) and ocr_res[0] is not None:
        for line in ocr_res[0]:
            box, (text, _) = line
            box = np.array(box).astype(int)

            cv2.polylines(img, [box], isClosed=True, color=(0, 255, 0), thickness=1)

            x, y = int(box[0][0]) + 2, int(box[0][1]) + 2
            cv2.putText(
                img,
                f"{text}",
                (x, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 0, 0),
                1,
                cv2.LINE_AA,
            )

    if export and title:
        cv2.imwrite(title, img)
    if show:
        plt.figure(figsize=(8, 6))
        plt.title(title)
        plt.imshow(img, cmap=cmap)
        plt.axis("off")
        plt.show()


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


def calculate_ROIs(img):
    _, W = img.shape[:2]
    roi_text_img = crop_image(img, (0, 20, 0, W))
    ocr_res = ocr.ocr(roi_text_img, cls=True)
    left = 0
    center = 0
    right = 0

    if ocr_res and ocr_res[0]:
        for line in ocr_res[0]:
            box, (text, _) = line
            if re.search("Table Of Contents", text):
                left = 0
            if re.search("Pictures", text):
                center = min(x[0] for x in box)
            if re.search("Parts List", text):
                right = min(x[0] for x in box)

    return left, center, right


# ====  start left side ====


def calculate_left(img, left, center, right):
    H, W = img.shape[:2]
    left = 0
    right_b = int(min((center or 0), right or 0))

    cropped = crop_image(img, (0, H, left, right_b))

    left_title, left_page, left_reference = calculate_left_header(cropped)
    # print("left-", left_title, left_page, left_reference)
    H, W = cropped.shape[:2]
    main_img = crop_image(cropped, (22, H, 0, W))

    color_params = {
        "selected": dict(h=207, s_low=98.0, s_high=100.0, v_low=82.3, v_high=86.3),
    }
    detector = ColorBlockDetector(color_params)
    results = detector.detect(main_img)
    selected_box = None
    if results and results["selected"]:
        selected_box = results["selected"][0]

    structured_data, selected = calculate_left_ocr_main_content(
        main_img, [left_title, left_page, left_reference], selected_box
    )

    return structured_data, selected


def calculate_left_header(img):
    H, W = img.shape[:2]
    header_img = crop_image(img, (0, 22, 0, W))
    ocr_res = ocr.ocr(header_img, cls=True)

    left_title = 0
    left_page = 0
    left_reference = 0
    if ocr_res and ocr_res[0]:
        for line in ocr_res[0]:
            box, (text, _) = line
            if re.search("Title", text):
                left_title = 0
            if re.search("Page", text):
                left_page = min(x[0] for x in box)
            if re.search("Reference", text):
                left_reference = min(x[0] for x in box)

    return left_title, left_page, left_reference


def calculate_left_ocr_main_content(img, starts, selected_box):
    ocr_res = ocr.ocr(img, cls=True)
    if ocr_res and ocr_res[0] and len(ocr_res[0]):
        data = calculate_left_ocr_to_structured_table(ocr_res, starts, selected_box)
        return data
    return []


def calculate_left_ocr_to_structured_table(
    ocr_result,
    starts=[0, 410.0, 445.0],
    selected_box=None,
    y_threshold=10,
):
    lines = []
    current_y = None
    row = {}
    for line in ocr_result[0]:
        box, (text, _) = line
        avg_y = np.mean([p[1] for p in box])
        avg_x = np.mean([p[0] for p in box])

        if current_y is None:
            current_y = avg_y

        header = (
            "title"
            if avg_x < starts[1]
            else "page"
            if avg_x < starts[2]
            else "reference"
        )

        if abs(avg_y - current_y) > y_threshold:
            if len(row) == 5:
                lines.append(row)
            row = {}
            current_y = avg_y
        if header == "title":
            row["start"] = (box[0][0] + box[3][0]) / 2
            row["h"] = avg_y
        row[header] = text
    if row and len(row) == 5:
        lines.append(row)

    data = calculate_left_build_hierarchy(lines, selected_box)

    return data


def calculate_left_build_hierarchy(
    data, selected_box=None, base_interval=20.0, child_offset=12.0
):
    if not data:
        return []

    starts = [d["start"] for d in data]
    min_start = min(starts)

    for d in data:
        diff = d["start"] - min_start
        d["level"] = (
            0
            if diff < base_interval / 2
            else 1
            if diff < base_interval * 3 / 2
            else 2
            if diff < base_interval * 5 / 2 + child_offset
            else 3
        )

    root = []
    stack = []

    selected_line = None

    for item in data:
        title = calculate_left_normalize_text(item["title"])
        selected = False
        if selected_box:
            selected = (
                item["h"] > selected_box[1]
                and item["h"] < selected_box[1] + selected_box[3]
            )
        if selected:
            selected_line = {
                "title": title,
                "page": item["page"],
                "reference": item["reference"],
                "box": selected_box,
            }
        node = {
            "title": title,
            "page": item["page"],
            "reference": item["reference"],
            "start": item["start"] or 0,
            "h": item["h"] or 0,
            "selected": selected,
            "children": [],
        }
        level = item["level"]

        while stack and stack[-1][0] >= level:
            stack.pop()

        if not stack:
            root.append(node)
        else:
            stack[-1][1]["children"].append(node)

        stack.append((level, node))

    return root, selected_line


def calculate_left_normalize_titles(data):
    if isinstance(data, list):
        for item in data:
            calculate_left_normalize_titles(item)
    elif isinstance(data, dict):
        if "title" in data:
            data["title"] = calculate_left_normalize_text(data["title"])
        if "children" in data and isinstance(data["children"], list):
            calculate_left_normalize_titles(data["children"])
    return data


def calculate_left_normalize_text(text: str) -> str:
    if not isinstance(text, str):
        return text

    text = text.strip()
    if text and text.startswith(("e ", "B ", "8 ", "] ")):
        text = text[2:].strip()

    return text


# ====  end left side ====

if __name__ == "__main__":
    input_image = (
        "input/SPC_WIN_2025-11-06_14-53-23_023.png"  # Path to your input image
    )
    orig_img = cv2.imread(input_image)

    H, W = orig_img.shape[:2]

    main_img = crop_image(orig_img, (80, H - 55, 0, W))
    H, W = main_img.shape[:2]

    left, center, right = calculate_ROIs(main_img)
    print("left, center, right", left, center, right)

    main_img = crop_image(main_img, (20, H, 0, W))
    H, W = main_img.shape[:2]

    calculate_left(main_img, left, center, right)
